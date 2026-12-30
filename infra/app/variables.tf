variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "asia-south1"
}

variable "image" {
  type        = string
  description = "Full image path for the first deployment"
}

variable "app_env" {
  type    = string
  default = "dev"
}
