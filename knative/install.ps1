$ErrorActionPreference = "Stop"

$ctx = "k3d-dwk-knative"

$servingVersion = "knative-v1.23.1"
$kourierVersion = "knative-v1.23.2"

$servingBase = "https://github.com/knative/serving/releases/download/$servingVersion"
$kourierBase = "https://github.com/knative-extensions/net-kourier/releases/download/$kourierVersion"

function Invoke-Kubectl {
    & kubectl --context $ctx @args

    if ($LASTEXITCODE -ne 0) {
        throw "kubectl command failed: $args"
    }
}

Write-Host "Checking Kubernetes cluster"
Invoke-Kubectl get nodes

Write-Host "Installing Knative Serving CRDs"
Invoke-Kubectl apply -f "$servingBase/serving-crds.yaml"

Write-Host "Installing Knative Serving"
Invoke-Kubectl apply -f "$servingBase/serving-core.yaml"

Write-Host "Installing Kourier"
Invoke-Kubectl apply -f "$kourierBase/kourier.yaml"

Write-Host "Configuring networking"
Invoke-Kubectl patch configmap config-network `
    -n knative-serving `
    --type merge `
    --patch 'data: {ingress-class: kourier.ingress.networking.knative.dev}'

Invoke-Kubectl wait `
    --for=condition=Available deployment --all `
    -n knative-serving --timeout=300s

Invoke-Kubectl wait `
    --for=condition=Available deployment --all `
    -n kourier-system --timeout=300s

Write-Host "Configuring Magic DNS"
Invoke-Kubectl apply -f "$servingBase/serving-default-domain.yaml"

Invoke-Kubectl wait `
    --for=condition=complete job/default-domain `
    -n knative-serving --timeout=300s

Write-Host "Installation complete"
Invoke-Kubectl get pods -n knative-serving
Invoke-Kubectl get pods -n kourier-system