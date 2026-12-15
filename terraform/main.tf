terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # State lives in S3 so every pipeline run updates the same resources
  # instead of creating duplicates. Bucket/key/region are passed in by
  # the release pipeline with -backend-config.
  backend "s3" {}
}

provider "aws" {
  region = var.aws_region
}

# Latest Amazon Linux 2023 AMI (no hardcoded AMI IDs)
data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
}

resource "aws_security_group" "web" {
  name        = "${var.app_name}-web-sg"
  description = "Allow HTTP traffic to ${var.app_name}"

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.app_name}-web-sg"
  }
}

resource "aws_instance" "web" {
  ami                         = data.aws_ami.al2023.id
  instance_type               = var.instance_type
  vpc_security_group_ids      = [aws_security_group.web.id]
  associate_public_ip_address = true

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    image = "${var.docker_image}:${var.image_tag}"
  })

  # A new image tag changes user_data, which replaces the instance
  # so it boots with the new version.
  user_data_replace_on_change = true

  tags = {
    Name = "${var.app_name}-web"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Elastic IP keeps the same public address across redeploys and
# AWS Academy session restarts.
resource "aws_eip" "web" {
  domain = "vpc"

  tags = {
    Name = "${var.app_name}-eip"
  }
}

resource "aws_eip_association" "web" {
  instance_id   = aws_instance.web.id
  allocation_id = aws_eip.web.id
}
