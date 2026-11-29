output "vpc_id" {
  description = "The ID of the provisioned VPC"
  value       = module.vpc.vpc_id
}

output "public_subnets" {
  description = "List of public subnet IDs"
  value       = module.vpc.public_subnet_ids
}

output "k8s_master_public_ip" {
  description = "Public IP of the Kubernetes Master control-plane node"
  value       = module.compute.master_public_ip
}

output "k8s_worker_public_ips" {
  description = "Public IPs of Kubernetes Worker nodes"
  value       = module.compute.worker_public_ips
}

output "notes_app_url" {
  description = "Public URL for accessing Notes Application via NodePort (30080)"
  value       = "http://${module.compute.master_public_ip}:30080"
}
