# Exercise 5.8 — Landscape

[Annotated CNCF Cloud Native Landscape](landscape-annotated.pdf)

**Green:** Technologies I directly used.

**Blue:** Technologies I indirectly used as dependencies.

## Directly used technologies

1. **Kubernetes** — Used throughout the course to deploy, manage and scale containerised applications.
2. **Docker** — Used throughout the course to build, tag and distribute container images.
3. **k3d** — Used to create and manage local Kubernetes clusters.
4. **K3s** — Used as the Kubernetes distribution for my local clusters.
5. **Helm** — Used to manage Kubernetes packages and monitoring components.
6. **Traefik** — Used for Ingress routing in Parts 1 and 2.
7. **PostgreSQL** — Used for persistent storage in the Ping-pong and Todo applications from Part 2 onwards.
8. **Local Path Provisioner** — Used to provision persistent storage for local PostgreSQL deployments.
9. **Google Cloud and GKE** — Used to deploy and manage cloud-based Kubernetes applications in Parts 3 and 4.
10. **Google Artifact Registry** — Used to store application container images for cloud deployments.
11. **GitHub Actions** — Used to automate image builds, CI/CD pipelines and deployments in Parts 3 and 4.
12. **Kubernetes Gateway API** — Used to configure HTTP routing and path rewriting in Parts 3 and 5.
13. **Kustomize** — Used to manage Kubernetes deployment configurations and image versions.
14. **Grafana Loki** — Used for centralised application logging from Exercise 2.10.
15. **Grafana Alloy** — Used to collect and forward application logs.
16. **Grafana** — Used to visualise application logs.
17. **Prometheus** — Used to query application metrics, evaluate canary deployments and monitor service mesh traffic in Exercises 4.3, 4.4 and 5.2–5.3.
18. **Argo CD** — Used to implement automated GitOps deployments and separate staging and production environments in Exercises 4.7–4.10.
19. **Argo Rollouts** — Used to implement canary deployments in Exercise 4.4.
20. **NATS** — Used for messaging between Todo application components from Exercise 4.6.
21. **NGINX** — Used to serve downloaded websites in Exercises 5.1 and 5.4.
22. **Istio** — Used to implement an ambient service mesh, traffic management and authorisation policies in Exercises 5.2 and 5.3.
23. **Kiali** — Used to visualise service mesh traffic, mTLS connections and traffic distribution in Exercises 5.2 and 5.3.
24. **Knative** — Used to implement serverless deployments, autoscaling, revision-based traffic splitting and scale-to-zero in Exercises 5.6 and 5.7.
25. **Kourier** — Used as the networking layer for Knative Serving in Exercises 5.6 and 5.7.

## Indirectly used technologies

1. **containerd** — Used as the container runtime within K3s.
2. **runc** — Used by the container runtime to execute containers.
3. **Flannel** — Used through K3s to provide pod networking.
4. **CoreDNS** — Used for internal Kubernetes DNS resolution and service discovery.
5. **Envoy** — Used by Istio and Kourier to manage and route network traffic.
6. **Metrics Server** — Used to provide Kubernetes resource metrics.

## Outside the course

- **Docker Compose** — Used to manage containerised applications in personal software projects, including Gridwise Finland.

Some technologies are included in this written inventory even though they may not have separate logos on the landscape. Argo represents both Argo CD and Argo Rollouts.