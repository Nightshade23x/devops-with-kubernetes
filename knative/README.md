# Exercise 5.6 — Trying serverless

This exercise demonstrates serverless application deployment, autoscaling and revision-based traffic splitting using Knative Serving.

## Environment

- Kubernetes: 1.34.13
- Knative Serving: 1.23.1
- Kourier: 1.23.2
- Local cluster: `dwk-knative`
- Networking: Magic DNS using sslip.io

## Installation

Create the local cluster:

```powershell
k3d cluster create dwk-knative `
    --image rancher/k3s:v1.34.13-k3s1 `
    --servers 1 `
    --agents 0 `
    --api-port "127.0.0.1:6551" `
    --port "127.0.0.1:9083:80@loadbalancer" `
    --k3s-arg "--disable=traefik@server:*" `
    --wait
```

Install Knative Serving, Kourier and Magic DNS:

```powershell
.\knative\install.ps1
```

## Deploying the application

```powershell
kubectl --context k3d-dwk-knative apply -f knative/manifests/hello.yaml

kubectl --context k3d-dwk-knative wait --for=condition=Ready ksvc/hello --timeout=180s
```

Access the application:

```powershell
$helloUrl = kubectl --context k3d-dwk-knative get ksvc hello -o jsonpath='{.status.url}'
$helloHost = ([uri]$helloUrl).Host

curl.exe --noproxy "*" -H "Host: $helloHost" http://localhost:9083/
```

## Autoscaling

The initial revision successfully scaled from one replica to zero replicas when idle. A subsequent HTTP request automatically activated a new pod and returned `Hello World!`.

## Traffic splitting

Deploy the second revision:

```powershell
kubectl --context k3d-dwk-knative apply -f knative/manifests/hello-v2.yaml

kubectl --context k3d-dwk-knative wait --for=condition=Ready revision/hello-00002 --timeout=180s
```

Configure traffic distribution:

```powershell
kubectl --context k3d-dwk-knative patch ksvc hello --type merge --patch-file knative/manifests/traffic-split.yaml
```

A merge patch is used to update traffic weights without modifying the immutable revision template.

### Test results

| Revision | Expected | Requests | Observed |
|---|---:|---:|---:|
| hello-00001 | 50% | 96 | 48% |
| hello-00002 | 50% | 104 | 52% |

All 200 requests succeeded. Both revisions were ready and their pods were running without restarts.

## Evidence

- [Hello World deployment](evidence/hello-world.txt)
- [Scale-to-zero and reactivation](evidence/autoscaling.txt)
- [Traffic distribution](evidence/traffic-distribution.csv)

The entire exercise was completed locally without additional cloud resources.

Knative reported non-blocking warnings concerning default container security settings.

## References

- [Knative installation](https://knative.dev/docs/admin/install/serving/install-serving-with-yaml/)
- [First service](https://knative.dev/docs/getting-started/first-service/)
- [Autoscaling](https://knative.dev/docs/getting-started/first-autoscale/)
- [Traffic splitting](https://knative.dev/docs/getting-started/first-traffic-split/)