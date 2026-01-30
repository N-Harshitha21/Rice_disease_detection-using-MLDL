#!/bin/bash

# Google Cloud Run Deployment Script for Rice Disease Detection API
# Make sure you have gcloud CLI installed and authenticated

set -e  # Exit on any error

# Configuration
PROJECT_ID="rice-disease-detection-app"  # Your Google Cloud Project ID
SERVICE_NAME="rice-disease-api"
REGION="us-central1"
IMAGE_NAME="gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Rice Disease Detection API - Cloud Run Deployment${NC}"
echo "=================================================="

# Check if PROJECT_ID is set
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}❌ Please set PROJECT_ID in this script${NC}"
    echo "Edit deploy-cloudrun.sh and set your Google Cloud Project ID"
    exit 1
fi

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ gcloud CLI is not installed${NC}"
    echo "Please install: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if user is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
    echo -e "${YELLOW}⚠️ Not authenticated with gcloud${NC}"
    echo "Please run: gcloud auth login"
    exit 1
fi

echo -e "${YELLOW}📋 Deployment Configuration:${NC}"
echo "Project ID: $PROJECT_ID"
echo "Service: $SERVICE_NAME"
echo "Region: $REGION"
echo "Image: $IMAGE_NAME"
echo

# Set the project
echo -e "${BLUE}🔧 Setting project...${NC}"
gcloud config set project $PROJECT_ID

# Enable required APIs
echo -e "${BLUE}🔧 Enabling required APIs...${NC}"
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

# Build and push the container image
echo -e "${BLUE}🏗️ Building container image...${NC}"
gcloud builds submit --tag $IMAGE_NAME .

# Deploy to Cloud Run
echo -e "${BLUE}🚀 Deploying to Cloud Run...${NC}"
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --memory 4Gi \
    --cpu 2 \
    --timeout 600 \
    --cpu-boost \
    --max-instances 10 \
    --port 8080 \
    --set-env-vars "TF_CPP_MIN_LOG_LEVEL=2"

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --platform managed --region $REGION --format 'value(status.url)')

echo
echo -e "${GREEN}✅ Deployment completed successfully!${NC}"
echo "=================================================="
echo -e "${GREEN}🌐 Service URL: ${SERVICE_URL}${NC}"
echo
echo -e "${YELLOW}📋 Next Steps:${NC}"
echo "1. Test the API:"
echo "   curl ${SERVICE_URL}/"
echo
echo "2. Update your Flutter app with the new URL:"
echo "   static const String _deployedUrl = '${SERVICE_URL}';"
echo
echo "3. Test prediction endpoint:"
echo "   curl -X POST ${SERVICE_URL}/predict -H 'Content-Type: application/json' -d '{\"image\": \"base64_image_data\"}'"
echo
echo -e "${BLUE}📊 Monitor your service:${NC}"
echo "https://console.cloud.google.com/run/detail/${REGION}/${SERVICE_NAME}/metrics?project=${PROJECT_ID}"