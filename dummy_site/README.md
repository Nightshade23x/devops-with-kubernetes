# Exercise 5.1 — DIY CRD & Controller

A Python Kubernetes controller that watches DummySite custom resources and automatically creates Deployments and Services.

Each generated Deployment uses a curl init container to download the requested HTML and Nginx to serve it.

## Deployment

```bash
k3d cluster start dwk
kubectl config use-context k3d-dwk
kubectl create namespace dummy-sites

docker build -t dummy-site-controller:5.1 ./dummy_site
k3d image import dummy-site-controller:5.1 -c dwk

kubectl apply -f dummy_site/manifests/crd.yaml
kubectl wait --for=condition=Established crd/dummysites.dwk.example.com
kubectl apply -f dummy_site/manifests/rbac.yaml
kubectl apply -f dummy_site/manifests/deployment.yaml
```

## Testing

```bash
kubectl apply -f dummy_site/examples/example-site.yaml
kubectl rollout status deployment/example-site -n dummy-sites
kubectl port-forward service/example-site -n dummy-sites 8091:80
```

Open http://localhost:8091.

Both example.com and the Wikipedia Kubernetes article were successfully downloaded and served. External assets such as CSS and images are not guaranteed to work.

Owner references enable automatic cleanup of generated resources when their DummySite is deleted.