terraform {
 required_version = ">= 1.6"
 required_providers {
  aws = { source = "hashicorp/aws", version = "~> 5.0" }
 }
}
variable "region" { type = string }
variable "artifact_bucket" { type = string }
provider "aws" { region = var.region }
resource "aws_s3_bucket" "artifacts" { bucket = var.artifact_bucket }
resource "aws_s3_bucket_public_access_block" "artifacts" {
 bucket = aws_s3_bucket.artifacts.id
 block_public_acls = true
 block_public_policy = true
 ignore_public_acls = true
 restrict_public_buckets = true
}
resource "aws_s3_bucket_versioning" "artifacts" {
 bucket = aws_s3_bucket.artifacts.id
 versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_server_side_encryption_configuration" "artifacts" {
 bucket = aws_s3_bucket.artifacts.id
 rule { apply_server_side_encryption_by_default { sse_algorithm = "AES256" } }
}
resource "aws_cloudwatch_log_group" "app" {
 name = "/payguard/application"
 retention_in_days = 14
}
