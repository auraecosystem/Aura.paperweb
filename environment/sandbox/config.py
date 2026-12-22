from azure.containerapps.sandbox import SandboxGroupClient

# Connect to your sandbox group
client = SandboxGroupClient(
    subscription="<sub-id>",
    resource_group="<rg>",
    region="eastus2",
)

# Create a sandbox
sb = client.begin_create_sandbox(disk="ubuntu").result()

# Write a file
sb.exec("echo hello world > hello_world.txt")

# Snapshot the sandbox
snapshot = sb.create_snapshot("checkpoint-1")
print(snapshot.name)
