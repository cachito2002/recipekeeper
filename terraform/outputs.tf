output "public_ip" {
  description = "Elastic IP of the web server"
  value       = aws_eip.web.public_ip
}

output "app_url" {
  description = "URL of the running application"
  value       = "http://${aws_eip.web.public_ip}/"
}

output "deployed_image" {
  description = "Docker image currently deployed"
  value       = "${var.docker_image}:${var.image_tag}"
}
