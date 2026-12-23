
data "google_project" "main" {
}

data "google_storage_bucket" "cloud-function-build-bucket" {
  name = var.cloud_function_source_code_bucket
}

data "archive_file" "cf-source" {
  type        = "zip"
  source_dir  = "${path.module}/cf-sources"
  output_path = "${path.root}/.terraform/tmp/cf-source-${data.google_project.main.number}-${var.cloud_function_location}-${var.cloud_function_name}.zip"
}
