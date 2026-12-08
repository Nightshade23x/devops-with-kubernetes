# Exercise 5.4 — Wikipedia with init and sidecar

A Kubernetes application that serves Wikipedia articles using an init container, a native sidecar container and Nginx.

## Architecture

- **Init container:** Downloads the Kubernetes Wikipedia article before Nginx starts.
- **Sidecar:** Downloads a random Wikipedia article at randomly selected intervals between 300 and 900 seconds.
- **Nginx:** Serves the current article through a shared emptyDir volume.
- **Service:** Provides local access through port forwarding.

The sidecar replaces the HTML only after a successful download, preserving the existing page if a download fails.

## Deployment

```bash
kubectl apply -f wikipedia_app/manifests/
kubectl rollout status deployment/wikipedia-app -n wikipedia-app
kubectl port-forward svc/wikipedia-app -n wikipedia-app 8093:80
```

Open http://localhost:8093/.

## Test results

| Test | Result |
|---|---|
| Initial article | Kubernetes |
| First random interval | 654 seconds |
| Random article | William & Mary Police Department |
| Next random interval | 774 seconds |
| Container restarts | 0 |
| HTTP response | 200 |

The article was successfully replaced without restarting Nginx.

## Evidence

### Initial article

![Initial Wikipedia article](evidence/initial-page.png)

### Random article

![Random Wikipedia article](evidence/random-page.png)

External assets and navigation links may not work because only the article HTML is downloaded.