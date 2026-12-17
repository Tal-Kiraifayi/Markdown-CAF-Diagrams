// Cloud self-host: Cloud lab (experimenter).
// The smallest workable Minecraft (Paper) server lab, deployed at subscription scope so the
// resource group itself is created, tagged and later deleted as one unit.
targetScope = 'subscription'

@description('Azure region for the lab.')
param location string = 'eastus'

@description('Resource group name. Keep the rg-caf-lab- prefix: teardown, verify and the cost check look for it.')
@minLength(12)
@maxLength(40)
param resourceGroupName string = 'rg-caf-lab-experimenter'

@description('Who owns this lab (a handle or team alias, not a personal e-mail). Written to the owner tag.')
param owner string

@description('Date after which the scheduled teardown deletes the lab, as yyyy-MM-dd. Written to the expires-on tag.')
@minLength(10)
@maxLength(10)
param expiresOn string

@description('A small burstable B-series size. 8 GiB (B2ms) is the smallest size that fits a 6 GB Paper heap plus the OS; Paper recommends 6-10 GB.')
@allowed([
  'Standard_B2ms'
  'Standard_B2s'
  'Standard_B2ls_v2'
  'Standard_B2als_v2'
  'Standard_B2s_v2'
])
param vmSize string = 'Standard_B2ms'

@description('Admin user name on the VM.')
param adminUsername string = 'labadmin'

@description('SSH public key (OpenSSH format). A public key is not a secret; there is no password.')
param sshPublicKey string

@description('The one CIDR allowed to reach SSH (22), for example 203.0.113.10/32.')
param sshSourceCidr string

@description('Paper (Minecraft) version, pinned. See https://fill.papermc.io/v3/projects/paper.')
param paperVersion string = '26.3'

@description('Paper build number, pinned. The download is checked against the SHA-256 Paper publishes for it.')
param paperBuild int = 277

@description('Ubuntu package for the Java runtime Paper needs (Paper 26.x needs Java 25).')
param javaPackage string = 'openjdk-25-jre-headless'

@description('Maximum Java heap for Paper.')
param javaMaxHeap string = '2G'

@description('Set true only if the lab owner accepts the Minecraft EULA (https://aka.ms/MinecraftEULA). Paper does not start without it.')
param acceptMinecraftEula bool = false

@description('Daily auto-shutdown time, HHmm.')
param autoShutdownTime string = '2300'

@description('Time zone for the auto-shutdown, a Windows time zone id.')
param autoShutdownTimeZone string = 'UTC'

@description('Monthly budget for the resource group, in the billing currency.')
param budgetAmount int = 10

@description('E-mail address that receives budget alerts.')
param budgetEmail string

@description('Budget start: the first day of the current month. Leave the default.')
param budgetStartDate string = utcNow('yyyy-MM-01')

var labTagValue = 'caf-diagrams-experimenter'
var tags = {
  lab: labTagValue
  owner: owner
  'expires-on': expiresOn
}

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: resourceGroupName
  location: location
  tags: tags
}

module lab 'lab.bicep' = {
  scope: rg
  name: 'caf-lab-resources'
  params: {
    location: location
    tags: tags
    vmSize: vmSize
    adminUsername: adminUsername
    sshPublicKey: sshPublicKey
    sshSourceCidr: sshSourceCidr
    paperVersion: paperVersion
    paperBuild: paperBuild
    javaPackage: javaPackage
    javaMaxHeap: javaMaxHeap
    acceptMinecraftEula: acceptMinecraftEula
    autoShutdownTime: autoShutdownTime
    autoShutdownTimeZone: autoShutdownTimeZone
    budgetAmount: budgetAmount
    budgetEmail: budgetEmail
    budgetStartDate: budgetStartDate
  }
}

output resourceGroupName string = rg.name
output vmName string = lab.outputs.vmName
output publicIpAddress string = lab.outputs.publicIpAddress
output gamePort int = 25565
