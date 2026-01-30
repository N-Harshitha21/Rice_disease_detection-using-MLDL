# 🔄 CI/CD Pipeline Setup Guide

## Overview
This CI/CD pipeline automatically deploys your Rice Disease Detection API to Cloud Run whenever you push changes to the main branch.

## Files Created
- `.github/workflows/deploy-cloud-run.yml` - Main deployment pipeline
- `.github/workflows/test-backend.yml` - Testing pipeline

## 🔐 Required Setup (One-time)

### 1. Enable GitHub Actions
Your repository now has GitHub Actions workflows, but you need to set up authentication.

### 2. Set up Workload Identity Federation (Recommended)
```bash
# Create a service account for GitHub Actions
gcloud iam service-accounts create github-actions-sa \
    --description="Service account for GitHub Actions" \
    --display-name="GitHub Actions SA"

# Grant necessary permissions
gcloud projects add-iam-policy-binding rice-disease-detection-app \
    --member="serviceAccount:github-actions-sa@rice-disease-detection-app.iam.gserviceaccount.com" \
    --role="roles/run.admin"

gcloud projects add-iam-policy-binding rice-disease-detection-app \
    --member="serviceAccount:github-actions-sa@rice-disease-detection-app.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

gcloud projects add-iam-policy-binding rice-disease-detection-app \
    --member="serviceAccount:github-actions-sa@rice-disease-detection-app.iam.gserviceaccount.com" \
    --role="roles/iam.serviceAccountUser"

# Create Workload Identity Pool
gcloud iam workload-identity-pools create "github-pool" \
    --project="rice-disease-detection-app" \
    --location="global" \
    --display-name="GitHub Actions Pool"

# Create Workload Identity Provider
gcloud iam workload-identity-pools providers create-oidc "github-provider" \
    --project="rice-disease-detection-app" \
    --location="global" \
    --workload-identity-pool="github-pool" \
    --display-name="GitHub Provider" \
    --attribute-mapping="google.subject=assertion.sub,attribute.actor=assertion.actor,attribute.repository=assertion.repository" \
    --issuer-uri="https://token.actions.githubusercontent.com"

# Bind the service account
gcloud iam service-accounts add-iam-policy-binding \
    "github-actions-sa@rice-disease-detection-app.iam.gserviceaccount.com" \
    --project="rice-disease-detection-app" \
    --role="roles/iam.workloadIdentityUser" \
    --member="principalSet://iam.googleapis.com/projects/$(gcloud projects describe rice-disease-detection-app --format='value(projectNumber)')/locations/global/workloadIdentityPools/github-pool/attribute.repository/YOUR_GITHUB_USERNAME/YOUR_REPO_NAME"
```

### 3. Add GitHub Secrets
In your GitHub repository, go to Settings → Secrets and variables → Actions, and add:

```
WIF_PROVIDER: projects/PROJECT_NUMBER/locations/global/workloadIdentityPools/github-pool/providers/github-provider
WIF_SERVICE_ACCOUNT: github-actions-sa@rice-disease-detection-app.iam.gserviceaccount.com
```

## 🚀 How It Works

### Automatic Triggers
- **Push to main/master**: Deploys to Cloud Run
- **Pull Request**: Runs tests only
- **Manual**: Can trigger deployment manually

### Pipeline Steps
1. **Checkout code**
2. **Authenticate with Google Cloud**
3. **Validate model files**
4. **Build and deploy to Cloud Run**
5. **Health check and verification**
6. **Report deployment status**

### Testing Pipeline
- **Model loading tests**
- **API endpoint tests**
- **Code quality checks**

## 📊 Pipeline Features

### ✅ Automated Deployment
- Source-based Cloud Run deployment
- Automatic health checks
- Rollback on failure

### ✅ Testing
- Model validation
- API testing
- Code linting

### ✅ Monitoring
- Deployment status reporting
- Health check verification
- Error reporting

## 🔧 Customization

### Environment Variables
Update in the workflow files:
- `PROJECT_ID`: Your Google Cloud project
- `SERVICE_NAME`: Cloud Run service name
- `REGION`: Deployment region

### Resource Configuration
Modify in `deploy-cloud-run.yml`:
```yaml
--memory 4Gi
--cpu 2
--timeout 600
--cpu-boost
```

### Branch Protection
Consider adding branch protection rules:
- Require pull request reviews
- Require status checks to pass
- Require up-to-date branches

## 🎯 Next Steps

1. **Complete the Workload Identity setup** above
2. **Push changes to trigger first deployment**
3. **Monitor the Actions tab** in GitHub
4. **Set up branch protection** for production safety

Your CI/CD pipeline is now ready for automatic deployments! 🎉