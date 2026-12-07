import logging
import os
import re
import time

from kubernetes import client, config, watch
from kubernetes.client.exceptions import ApiException


GROUP = "dwk.example.com"
VERSION = "v1"
PLURAL = "dummysites"
NAMESPACE = os.getenv("POD_NAMESPACE", "dummy-sites")
URL_ANNOTATION = "dwk.example.com/website-url"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


def is_owned_by(resource, uid):
    references = resource.metadata.owner_references or []
    return any(reference.uid == uid for reference in references)


def reconcile(site, apps_api, core_api):
    metadata = site["metadata"]

    if metadata.get("deletionTimestamp"):
        return

    name = metadata["name"]
    uid = metadata["uid"]
    namespace = metadata["namespace"]
    website_url = site["spec"]["website_url"]

    if not re.fullmatch(r"[a-z][a-z0-9-]{0,61}[a-z0-9]|[a-z]", name):
        logger.error("Unsupported DummySite name: %s", name)
        return

    labels = {
        "app": "dummy-site",
        "dummy-site-uid": uid,
    }

    owner = {
        "apiVersion": f"{GROUP}/{VERSION}",
        "kind": "DummySite",
        "name": name,
        "uid": uid,
        "controller": True,
    }

    deployment = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {
            "name": name,
            "namespace": namespace,
            "labels": labels,
            "ownerReferences": [owner],
            "annotations": {
                URL_ANNOTATION: website_url,
            },
        },
        "spec": {
            "replicas": 1,
            "selector": {
                "matchLabels": labels,
            },
            "template": {
                "metadata": {
                    "labels": labels,
                },
                "spec": {
                    "automountServiceAccountToken": False,
                    "securityContext": {
                        "fsGroup": 1000,
                    },
                    "initContainers": [
                        {
                            "name": "download-website",
                            "image": "curlimages/curl:8.12.1",
                            "args": [
                                "--fail",
                                "--silent",
                                "--show-error",
                                "--location",
                                "--max-time",
                                "60",
                                "--proto",
                                "=http,https",
                                "--proto-redir",
                                "=http,https",
                                "--output",
                                "/website/index.html",
                                "--",
                                website_url,
                            ],
                            "volumeMounts": [
                                {
                                    "name": "website",
                                    "mountPath": "/website",
                                }
                            ],
                        }
                    ],
                    "containers": [
                        {
                            "name": "nginx",
                            "image": "nginx:1.28-alpine",
                            "ports": [
                                {
                                    "containerPort": 80,
                                }
                            ],
                            "volumeMounts": [
                                {
                                    "name": "website",
                                    "mountPath": "/usr/share/nginx/html",
                                    "readOnly": True,
                                }
                            ],
                        }
                    ],
                    "volumes": [
                        {
                            "name": "website",
                            "emptyDir": {},
                        }
                    ],
                },
            },
        },
    }

    service = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {
            "name": name,
            "namespace": namespace,
            "labels": labels,
            "ownerReferences": [owner],
        },
        "spec": {
            "type": "ClusterIP",
            "selector": labels,
            "ports": [
                {
                    "port": 80,
                    "targetPort": 80,
                }
            ],
        },
    }

    try:
        existing = apps_api.read_namespaced_deployment(
            name, namespace
        )

        if not is_owned_by(existing, uid):
            raise RuntimeError(
                f"Deployment {name} has a different owner"
            )

        annotations = existing.metadata.annotations or {}

        if annotations.get(URL_ANNOTATION) != website_url:
            apps_api.patch_namespaced_deployment(
                name,
                namespace,
                {
                    "metadata": {
                        "annotations": {
                            URL_ANNOTATION: website_url,
                        }
                    },
                    "spec": {
                        "template": deployment["spec"]["template"],
                    },
                },
            )
            logger.info("Updated Deployment: %s", name)

    except ApiException as exc:
        if exc.status != 404:
            raise

        apps_api.create_namespaced_deployment(
            namespace, deployment
        )
        logger.info("Created Deployment: %s", name)

    try:
        existing = core_api.read_namespaced_service(
            name, namespace
        )

        if not is_owned_by(existing, uid):
            raise RuntimeError(
                f"Service {name} has a different owner"
            )

    except ApiException as exc:
        if exc.status != 404:
            raise

        core_api.create_namespaced_service(
            namespace, service
        )
        logger.info("Created Service: %s", name)


def safe_reconcile(site, apps_api, core_api):
    try:
        reconcile(site, apps_api, core_api)
    except Exception:
        logger.exception(
            "Failed to reconcile DummySite %s",
            site.get("metadata", {}).get("name"),
        )


def main():
    config.load_incluster_config()

    custom_api = client.CustomObjectsApi()
    apps_api = client.AppsV1Api()
    core_api = client.CoreV1Api()

    logger.info(
        "DummySite controller started in namespace %s",
        NAMESPACE,
    )

    while True:
        watcher = watch.Watch()

        try:
            sites = custom_api.list_namespaced_custom_object(
                GROUP,
                VERSION,
                NAMESPACE,
                PLURAL,
            )

            for site in sites["items"]:
                safe_reconcile(site, apps_api, core_api)

            resource_version = sites["metadata"]["resourceVersion"]

            for event in watcher.stream(
                custom_api.list_namespaced_custom_object,
                GROUP,
                VERSION,
                NAMESPACE,
                PLURAL,
                resource_version=resource_version,
                timeout_seconds=30,
                _request_timeout=45,
            ):
                if event["type"] in ("ADDED", "MODIFIED"):
                    safe_reconcile(
                        event["object"],
                        apps_api,
                        core_api,
                    )

                elif event["type"] == "DELETED":
                    logger.info(
                        "DummySite deleted: %s",
                        event["object"]["metadata"]["name"],
                    )

        except Exception:
            logger.exception("Controller watch interrupted")
            time.sleep(5)

        finally:
            watcher.stop()


if __name__ == "__main__":
    main()