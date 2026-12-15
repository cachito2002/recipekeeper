variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

variable "app_name" {
  description = "Name prefix for AWS resources"
  type        = string
  default     = "recipekeeper"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "docker_image" {
  description = "Docker Hub image name, e.g. username/recipekeeper"
  type        = string
}

variable "image_tag" {
  description = "Docker image tag to deploy (a git commit SHA)"
  type        = string
}
