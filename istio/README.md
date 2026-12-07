# Exercise 5.2 — Getting started with Istio service mesh

## Environment

- k3d cluster: `dwk-istio`
- Kubernetes: 1.34.13
- Istio: 1.32.1
- Gateway API: 1.6.1
- Data plane: Ambient mode

## Istio installation

```powershell
istioctl install --context k3d-dwk-istio `
    --set profile=ambient `
    --set values.global.platform=k3d `
    --set values.cni.cniBinDir=/var/lib/rancher/k3s/data/cni `
    --set values.cni.cniConfDir=/var/lib/rancher/k3s/agent/etc/cni/net.d `
    --skip-confirmation
```

The CNI binary directory required an explicit override to match the newer K3s containerd configuration.

## Implementation

- Deployed Bookinfo using the official Istio sample manifests.
- Configured the ingress gateway and enrolled Bookinfo in the ambient mesh.
- Installed Prometheus and Kiali.
- Verified mutual TLS using the Kiali traffic graph.
- Implemented Layer 4 authorization using ztunnel.
- Installed a waypoint proxy and implemented Layer 7 authorization.
- Configured 90/10 weighted traffic routing.

## Results

| Test | Result |
|---|---|
| Unauthorized TCP connection | Connection reset |
| Unauthorized DELETE | Access denied |
| Unauthorized GET | Access denied |
| Authorized GET | Successful |
| Reviews v1 requests | 94/100 |
| Reviews v2 requests | 6/100 |
| Reviews v3 requests | 0/100 |

All pods were running without restarts. Istio reported annotation-placement warnings on generated ingress resources, but functionality was unaffected.

## References

https://istio.io/latest/docs/ambient/getting-started/
