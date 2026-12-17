// Example parameters for the Cloud lab (experimenter). Copy to main.bicepparam (git-ignored) and fill in.
// No secrets here: the SSH key is a public key and there is no password.
using 'main.bicep'

param location = 'eastus'
param resourceGroupName = 'rg-caf-lab-experimenter'
param owner = 'lab-owner-alias'
param expiresOn = '2027-01-31'
param vmSize = 'Standard_B2ms'
param sshPublicKey = 'ssh-ed25519 AAAA...replace-with-your-public-key lab'
param sshSourceCidr = '203.0.113.10/32'
param paperVersion = '26.3'
param paperBuild = 277
param javaPackage = 'openjdk-25-jre-headless'
param acceptMinecraftEula = false
param autoShutdownTime = '2300'
param autoShutdownTimeZone = 'UTC'
param budgetAmount = 10
param budgetEmail = 'lab-alerts@example.com'
