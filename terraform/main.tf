# ==============================================================================
# Root Terraform Orchestration: Modular Infrastructure
# Provisions VPC Networking, Security Groups, and K8s Compute Nodes
# ==============================================================================

module "vpc" {
  source              = "./modules/vpc"
  environment         = var.environment
  vpc_cidr            = var.vpc_cidr
  public_subnet_cidrs = var.public_subnet_cidrs
  availability_zones  = var.availability_zones
}

module "compute" {
  source              = "./modules/compute"
  environment         = var.environment
  vpc_id              = module.vpc.vpc_id
  public_subnet_id    = module.vpc.public_subnet_ids[0]
  instance_type       = var.instance_type
  worker_count        = var.worker_count
  ssh_public_key_path = var.ssh_public_key_path
}

# Generate dynamic Ansible inventory automatically from Terraform outputs
resource "local_file" "ansible_inventory" {
  filename = "${path.module}/../ansible/inventory.ini"
  content  = <<-EOT
[k8s_master]
master ansible_host=${module.compute.master_public_ip} ansible_user=ubuntu

[k8s_workers]
%{ for index, ip in module.compute.worker_public_ips ~}
worker-${index + 1} ansible_host=${ip} ansible_user=ubuntu
%{ endfor ~}

[k8s_cluster:children]
k8s_master
k8s_workers

[all:vars]
ansible_python_interpreter=/usr/bin/python3
ansible_ssh_common_args='-o StrictHostKeyChecking=no'
  EOT
}
