#!/bin/bash

# Complete CI/CD Pipeline Setup Script
set -e

PROJECT_ID="rice-disease-detection-app"
GITHUB_REPO="YOUR_GITHUB_USERNAME/YOUR_REPO_NAME"  # Update this!

echo "🔧 Setting up CI/CD Pipeline for Rice Disease Detection API"
echo "Project: $PROJECT_ID"
echo "GitHub Repo: $GITHUB_REPO"
echo

# Check if user is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
    echo "❌ Please authenticate with gcloud first: gcloud auth login"
    exit 1
fi

# Set project
gcloud config set project $PROJECT_ID

echo "📋 Step 1: Creating service account for GitHub Actions..."

# Create service account
gcloud iam service-accounts create github-actions-sa \
    --description="Service account for GitHub Actions CI/CD" \
    --display-name="GitHub Actions SA" || echo "Service account may already exist"

# Grant required roles
echo "🔐 Step 2: Granting IAM permissions..."
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:github-actions-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/run.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:github-actions-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:github-actions-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/cloudbuild.builds.builder"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:github-actions-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --role="roles/iam.serviceAccountUser"

# Get project number
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')

echo "🌐 Step 3: Setting up Workload Identity Federation..."

# Create Workload Identity Pool
gcloud iam workload-identity-pools create "github-pool" \
    --project="$PROJECT_ID" \
    --location="global" \
    --display-name="GitHub Actions Pool" || echo "Pool may already exist"

# Create Workload Identity Provider
gcloud iam workload-identity-pools providers create-oidc "github-provider" \
    --project="$PROJECT_ID" \
    --location="global" \
    --workload-identity-pool="github-pool" \
    --display-name="GitHub Provider" \
    --attribute-mapping="google.subject=assertion.sub,attribute.actor=assertion.actor,attribute.repository=assertion.repository" \
    --issuer-uri="https://token.actions.githubusercontent.com" || echo "Provider may already exist"

# Bind service account (you'll need to update GITHUB_REPO)
if [ "$GITHUB_REPO" != "YOUR_GITHUB_USERNAME/YOUR_REPO_NAME" ]; then
    echo "🔗 Step 4: Binding service account..."
    gcloud iam service-accounts add-iam-policy-binding \
        "github-actions-sa@$PROJECT_ID.iam.gserviceaccount.com" \
        --project="$PROJECT_ID" \
        --role="roles/iam.workloadIdentityUser" \
        --member="principalSet://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/github-pool/attribute.repository/$GITHUB_REPO"
else
    echo "⚠️  Please update GITHUB_REPO in this script with your actual GitHub repository"
fi

echo
echo "✅ CI/CD Setup Complete!"
echo "========================================"
echo
echo "📝 GitHub Secrets to add:"
echo "Go to: https://github.com/$GITHUB_REPO/settings/secrets/actions"
echo
echo "WIF_PROVIDER: projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/github-pool/providers/github-provider"
echo "WIF_SERVICE_ACCOUNT: github-actions-sa@$PROJECT_ID.iam.gserviceaccount.com"
echo
echo "🚀 Next steps:"
echo "1. Add the secrets above to your GitHub repository"
echo "2. Update GITHUB_REPO in this script and re-run if needed"
echo "3. Push changes to trigger your first automated deployment"
echo "4. Monitor: https://github.com/$GITHUB_REPO/actions"
echo
echo "📊 Cloud Console monitoring:"
echo "https://console.cloud.google.com/run/detail/us-central1/rice-disease-api?project=$PROJECT_ID"