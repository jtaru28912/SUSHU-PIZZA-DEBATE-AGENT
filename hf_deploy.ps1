param(
    [Parameter(Mandatory = $true)]
    [string]$RepoId,

    [string]$FolderPath = ".",
    [string]$SpaceSdk = "docker",
    [ValidateSet("public", "private")]
    [string]$Visibility = "public"
)

$ErrorActionPreference = "Stop"

Write-Host "Checking Hugging Face CLI availability..."
if (-not (Get-Command hf -ErrorAction SilentlyContinue)) {
    Write-Host "Installing huggingface_hub CLI into the active environment..."
    python -m pip install huggingface_hub
}

Write-Host "Authenticating with Hugging Face..."
hf auth login

$createArgs = @(
    "repos", "create", $RepoId,
    "--repo-type", "space",
    "--space-sdk", $SpaceSdk,
    "--exist-ok"
)

if ($Visibility -eq "private") {
    $createArgs += "--private"
}

Write-Host "Creating or reusing Space $RepoId ..."
hf @createArgs

Write-Host "Uploading project files from $FolderPath ..."
hf upload $RepoId $FolderPath . --repo-type space --commit-message "Deploy AutoGen Agent ChatBot"

Write-Host "Deployment submitted."
Write-Host "Space URL: https://huggingface.co/spaces/$RepoId"
Write-Host "Remember to set OPENAI_API_KEY in your Space Settings > Variables and secrets."
