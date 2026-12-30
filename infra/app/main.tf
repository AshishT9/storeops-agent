terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 6.2, < 8.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  service = "storeops-agent"
  # Environment variable => Secret Manager secret. Create the values outside Terraform.
  secrets = { for name in ["GOOGLE_API_KEY", "SESSION_SECRET", "STAFF_TOKEN"] : name => "${local.service}-${lower(replace(name, "_", "-"))}" }
}

resource "google_service_account" "app" {
  account_id   = local.service
  display_name = "Runtime identity for ${local.service}"
}

resource "google_secret_manager_secret_iam_member" "read" {
  for_each  = local.secrets
  secret_id = each.value
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.app.email}"
}

resource "google_cloud_run_v2_service" "app" {
  name                = local.service
  location            = var.region
  deletion_protection = false

  template {
    service_account = google_service_account.app.email

    # State is held in memory, so exactly one instance may run.
    scaling {
      min_instance_count = 1
      max_instance_count = 1
    }

    containers {
      image = var.image

      ports {
        container_port = 8080
      }

      env {
        name  = "APP_ENV"
        value = var.app_env
      }

      dynamic "env" {
        for_each = local.secrets
        content {
          name = env.key
          value_source {
            secret_key_ref {
              secret  = env.value
              version = "latest"
            }
          }
        }
      }

      liveness_probe {
        http_get {
          path = "/health"
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [template[0].containers[0].image] # Cloud Build deploys new images.
  }

  depends_on = [google_secret_manager_secret_iam_member.read]
}

output "url" {
  value = google_cloud_run_v2_service.app.uri
}
