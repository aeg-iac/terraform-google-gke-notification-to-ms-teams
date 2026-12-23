
variable "topic_name" {
  description = "Name of topic for GKE to publish notification"
  type        = string
  default     = "gcp-gke-notifications"
}

variable "topic_labels" {
  description = "Labels of topic"
  type        = map(string)
  default     = {}
}

variable "cloud_function_name" {
  description = "Cloud function name to handle GKE notifications"
  type        = string
  default     = "gke-ntfy-to-ms-teams"
}

variable "cloud_function_service_account_name" {
  description = "Name of service account for Cloud Function"
  type        = string
  default     = "cf-gke-ntfy-to-ms-teams"
}

variable "cloud_function_location" {
  description = "Cloud function location"
  type        = string
  default     = "asia-northeast1"
}

variable "ms_teams_webhook_url" {
  description = "MS Teams webhook URL"
  type        = string
}

# For build cloud function
variable "cloud_function_source_code_bucket" {
  type        = string
  description = "A bucket to store cloud function source code"
}
