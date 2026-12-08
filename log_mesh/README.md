# Exercise 5.3 — Log app, the Service Mesh Edition

The Log output application is deployed in an Istio ambient service mesh alongside Ping-pong, PostgreSQL and two versions of a new greeter microservice.

## Architecture

- Istio Gateway exposes `/status` and `/pingpong`.
- Log output retrieves the ping count and greeting from separate services.
- PostgreSQL persists the ping counter.
- An Istio waypoint and HTTPRoute distribute greeter requests with a 75/25 traffic split.
- Both greeter versions reuse the same Docker image with different environment variables.

## Testing

400 requests were sent through the Log output application.

| Version | Configured weight | Requests | Observed percentage |
|---|---:|---:|---:|
| Greeter v1 | 75% | 318 | 79.5% |
| Greeter v2 | 25% | 82 | 20.5% |

All 400 requests succeeded. Both versions received traffic, and all application pods were running without restarts.

Kiali confirmed service communication and mutual TLS encryption.

## Evidence

![Kiali traffic graph](evidence/traffic-split.png)

## Environment

- Kubernetes 1.34.13
- Istio 1.32.1
- Local k3d cluster: `dwk-istio`
- Namespace: `log-mesh`

The implementation runs locally without requiring additional Google Cloud resources.

Istio reported non-blocking annotation and service port naming warnings.