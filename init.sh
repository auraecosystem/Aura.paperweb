aca sandbox create \
  --disk ubuntu \
  --label name=aura.paperweb

aca sandbox exec -l name=aura.paperweb -c "echo 'Hello from ACA Sandbox.'"

aca sandbox delete -l name=my-first-sandbox --yes
