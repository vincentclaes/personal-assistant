terraform {
  required_version = ">= 1.5.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.37.0"
    }
  }
}

# A separate local state: never use the legacy ECS backend in ../../terraform.
provider "aws" {
  region              = "eu-west-1"
  profile             = "vincent"
  allowed_account_ids = ["077590795309"]
}

resource "aws_lightsail_instance" "james" {
  name              = "openclaw-james"
  availability_zone = "eu-west-1a"
  blueprint_id      = "ubuntu_22_04"
  bundle_id         = "micro_3_0"
  ip_address_type   = "dualstack"
  key_pair_name     = "openclaw-james-ssh"

  # The SSH key pair already exists. Host software/configuration is recovered
  # separately under ../host and ../config; user_data is not a recovery backup.
  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_lightsail_static_ip" "james" {
  name = "openclaw-james-ip"

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_lightsail_static_ip_attachment" "james" {
  static_ip_name = aws_lightsail_static_ip.james.name
  instance_name  = aws_lightsail_instance.james.name

  lifecycle {
    prevent_destroy = true
  }
}

variable "manage_firewall" {
  description = "Opt in to writing the captured firewall rules. This resource cannot be imported."
  type        = bool
  default     = false
}

resource "aws_lightsail_instance_public_ports" "james" {
  # AWS provider 6.37.0 cannot import this resource. Leave it disabled for the
  # read-only adoption plan; enabling it schedules an explicit firewall write.
  count         = var.manage_firewall ? 1 : 0
  instance_name = aws_lightsail_instance.james.name

  # Preserve the observed firewall. The gateway itself listens on loopback.
  # Tightening these rules is a separate live change.
  dynamic "port_info" {
    for_each = toset([22, 18789])
    content {
      from_port  = port_info.value
      to_port    = port_info.value
      protocol   = "tcp"
      cidrs      = ["0.0.0.0/0"]
      ipv6_cidrs = ["::/0"]
    }
  }

  lifecycle {
    prevent_destroy = true
  }
}

output "public_ip" {
  value = aws_lightsail_static_ip.james.ip_address
}

output "instance_name" {
  value = aws_lightsail_instance.james.name
}
