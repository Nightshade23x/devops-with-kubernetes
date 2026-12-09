# Exercise 5.7 — Deploy to serverless

The Ping-pong application has been converted from a standard Kubernetes Deployment to a Knative Service, enabling automatic scaling and scale-to-zero.

## Architecture

- Log Output: standard Kubernetes Deployment with log writer and reader containers.
- Ping-pong: Knative Service with a minimum of zero and maximum of three replicas.
- PostgreSQL: StatefulSet with a 1 GiB persistent volume claim.
- Networking: Knative Serving with Kourier.

Log Output communicates with Ping-pong using its fully qualified Kubernetes DNS name:

`http://ping-pong.log-serverless.svc.cluster.local`

The Log Output readiness endpoint checks local files without sending requests to Ping-pong, allowing Ping-pong to scale to zero.

Browser access to `/pingpong` is implemented through the Log Output HTTP server instead of a Gateway API hostname rewrite.

## Deployment

The exercise uses the existing `dwk-knative` cluster from Exercise 5.6.

Build and import the application images:

```powershell
docker build -t dev.local/ping-pong:5.7 ping_pong
docker build -t log-output:5.7 -f log_serverless/Dockerfile .
k3d image import dev.local/ping-pong:5.7 log-output:5.7 -c dwk-knative
```

During testing, the existing Ping-pong image from Exercise 5.3 was reused and retagged.

Create the namespace and database secret:

```powershell
$ctx = "k3d-dwk-knative"

kubectl --context $ctx apply -f log_serverless/manifests/namespace.yaml

$password = [guid]::NewGuid().ToString("N")

kubectl --context $ctx create secret generic ping-pong-db-secret -n log-serverless --from-literal="POSTGRES_PASSWORD=$password"

Remove-Variable password
```

Create the secret only once for a fresh database.

Deploy PostgreSQL:

```powershell
kubectl --context $ctx apply -f log_serverless/manifests/postgres.yaml

kubectl --context $ctx rollout status statefulset/ping-pong-postgres -n log-serverless --timeout=180s
```

Deploy Ping-pong and Log Output:

```powershell
kubectl --context $ctx apply -f log_serverless/manifests/ping-pong.yaml

kubectl --context $ctx wait --for=condition=Ready ksvc/ping-pong -n log-serverless --timeout=180s

kubectl --context $ctx apply -f log_serverless/manifests/log-output.yaml

kubectl --context $ctx rollout status deployment/log-output -n log-serverless --timeout=180s
```

## Application access

```powershell
kubectl --context $ctx port-forward svc/log-output -n log-serverless 9084:3000
```

- Log Output: http://localhost:9084/status
- Ping-pong: http://localhost:9084/pingpong
- Readiness: http://localhost:9084/health

## Verification

| Test stage | Ping-pong desired replicas | Database counter |
|---|---:|---:|
| Before idle period | 2 | 16 |
| Scale to zero | 0 | 16 |
| Automatic reactivation | 2 | 16 |
| Subsequent Ping-pong request | 2 at reactivation | 17 |

The Ping-pong revision automatically scaled to zero when idle. Accessing Log Output automatically activated new Ping-pong pods and retrieved the existing counter from PostgreSQL.

A subsequent Ping-pong request returned `pong 16` and increased the stored counter to 17.

## Evidence

- [Autoscaling, reactivation and counter persistence](evidence/autoscaling.txt)

The exercise was completed entirely locally without provisioning additional cloud resources.