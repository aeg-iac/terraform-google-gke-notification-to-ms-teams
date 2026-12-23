
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

resource "google_service_account" "cf-function" {
  account_id   = var.cloud_function_service_account_name
  display_name = "Forward GKE notification to MS Teams"
}

resource "google_pubsub_topic" "main" {
  name   = var.topic_name
  labels = var.topic_labels
}

resource "google_storage_bucket_object" "cf-source" {
  name   = "${var.cloud_function_name}/cf-source-by-tf-${data.archive_file.cf-source.output_sha256}.zip"
  bucket = data.google_storage_bucket.cloud-function-build-bucket.name
  source = data.archive_file.cf-source.output_path
}

resource "google_cloudfunctions2_function" "main" {
  name        = var.cloud_function_name
  description = "GKE Notification Handler"
  location    = var.cloud_function_location

  build_config {
    runtime     = "python310"
    entry_point = "main"

    source {
      storage_source {
        bucket = google_storage_bucket_object.cf-source.bucket
        object = google_storage_bucket_object.cf-source.name
      }
    }
  }

  service_config {
    service_account_email          = google_service_account.cf-function.email
    all_traffic_on_latest_revision = true
    ingress_settings               = "ALLOW_ALL"

    max_instance_count               = 2
    max_instance_request_concurrency = 1

    available_cpu    = 0.167
    available_memory = "256Mi"

    timeout_seconds = 60

    environment_variables = {
      MS_TEAMS_WEBHOOK = var.ms_teams_webhook_url
    }
  }

  event_trigger {
    event_type            = "google.cloud.pubsub.topic.v1.messagePublished"
    retry_policy          = "RETRY_POLICY_RETRY"
    pubsub_topic          = google_pubsub_topic.main.id
    service_account_email = google_service_account.cf-function.email
    trigger_region        = var.cloud_function_location
  }
}

resource "google_cloud_run_service_iam_member" "cf-function" {
  location = google_cloudfunctions2_function.main.location
  project  = google_cloudfunctions2_function.main.project
  service  = google_cloudfunctions2_function.main.name
  role     = "roles/run.invoker"
  member   = google_service_account.cf-function.member
}
