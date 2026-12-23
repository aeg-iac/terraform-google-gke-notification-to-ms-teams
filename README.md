# terraform-google-gke-events-to-msteams

Create a Pub/Sub topic for GKE to publish notifications, a Cloud Function will listen for messages and forward them to the Microsoft Teams channel. By default this terraform will create a Pub/Sub topic `gcp-gke-notifications` for GKE cluster.

```mermaid

flowchart LR
  gke(GKE)
  style gke stroke-dasharray: 5 5

  subgraph m1["[terraform-google-gke-events-to-msteams]"]
    pubsub(Pub/Sub Topic)
    cloudfunction(Cloud Function)
    sa(Service Account)
  end
  style m1 stroke-dasharray: 5 5,white-space: nowrap

  webhook(((MS Teams<br>Webhook)))
  pubsub --> cloudfunction
  cloudfunction --> webhook
  sa -. attach .-> cloudfunction

  gke --> pubsub

```


## Variables

| Variable                           | Default Value |
|------------------------------------|---------------|
|topic_name                          | `gcp-gke-notifications` |
|topic_labels                        | `{}` |
|cloud_function_name                 | `gke-ntfy-to-ms-teams` |
|cloud_function_service_account_name | `cf-gke-ntfy-to-ms-teams` |
|cloud_function_location             | `asia-northeast1` |
|ms_teams_webhook_url                | |


## How to use

> [!NOTE]
> This terraform won't modify your GKE cluster, you need modify your GKE cluster to send notification to topic by your self.

```tf
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

provider "google" {
  project = YOUR_GCP_PROJECT
}

module "gke-notification" {
  source = "github.com/aeg-iac/terraform-google-gke-notification-to-ms-teams?ref=v1.0.0"

  cloud_function_source_code_bucket = "cloud-function-source-code-gcs-bucket"

  ms_teams_webhook_url = "https://example.webhook.office.com/webhookb2/xxxxx"
}

resource "google_container_cluster" "your-gke-cluster" {
  notification_config {
    pubsub {
      enabled = true
      topic   = module.gke-notification.topic_id
    }
  }
}
```

## Test notification

Please change env variable before you run the publish command

```sh
TEST_GCP_PROJECT=your-gcp-project-name
TEST_PUBSUB_TOPIC=topic-name-you-created

gcloud pubsub topics publish --project=${TEST_GCP_PROJECT} ${TEST_PUBSUB_TOPIC} \
    --message='Node pool projects/my-project/locations/asia-northeast1/clusters/an1-gke-prod1/nodePools/spot-pool1 is upgrading to version 1.27.8-gke.1067004.' \
    --attribute=cluster_location=asia-northeast1,cluster_name=an1-gke-prod1,project_id=43843288404,type_url=type.googleapis.com/google.container.v1beta1.UpgradeEvent
```
