#!/usr/bin/env bash
# OmniRoute på Azure – kør i Azure Cloud Shell (Bash): https://shell.azure.com
# Opretter: 1 ressourcegruppe, 1 lille Linux-VM (Standard_B2ats_v2, samme størrelse som Azures
# 12-måneders gratis-niveau), 64 GB P6-disk, offentlig IP med HTTPS (Caddy + Let's Encrypt).
# Alle hemmeligheder laves på selve VM'en og vises aldrig her.
set -euo pipefail

RG="${RG:-agentboss-omniroute}"
LOC="${LOC:-swedencentral}"
VM="${VM:-omniroute}"
SIZE="${SIZE:-Standard_B2ats_v2}"
DNS="${DNS:-omniroute-$(openssl rand -hex 3)}"
FQDN="${DNS}.${LOC}.cloudapp.azure.com"

echo ">> Opretter ressourcegruppe $RG i $LOC"
az group create -n "$RG" -l "$LOC" -o none

CI=$(mktemp)
cat > "$CI" <<CLOUDINIT
#cloud-config
package_update: true
packages: [docker.io, openssl]
write_files:
  - path: /opt/omniroute/Caddyfile
    content: |
      ${FQDN} {
        encode gzip
        reverse_proxy omniroute:20128
      }
  - path: /opt/omniroute/setup.sh
    permissions: '0700'
    content: |
      #!/bin/bash
      set -e
      cd /opt/omniroute
      # 2 GB swap, fordi VM'en kun har 1 GB RAM
      if [ ! -f /swapfile ]; then fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab; fi
      if [ ! -f .env ]; then
        umask 077
        PW=\$(openssl rand -base64 18 | tr -d '/+=')
        echo "\$PW" > dashboard-password.txt
        cat > .env <<ENV
      INITIAL_PASSWORD=\$PW
      JWT_SECRET=\$(openssl rand -base64 48 | tr -d '\n')
      API_KEY_SECRET=\$(openssl rand -hex 32)
      STORAGE_ENCRYPTION_KEY=\$(openssl rand -hex 32)
      OMNIROUTE_WS_BRIDGE_SECRET=\$(openssl rand -hex 32)
      REQUIRE_API_KEY=true
      AUTH_COOKIE_SECURE=true
      NEXT_PUBLIC_BASE_URL=https://${FQDN}
      DATA_DIR=/app/data
      OMNIROUTE_MEMORY_MB=768
      ENV
      fi
      docker network create omni 2>/dev/null || true
      docker rm -f omniroute caddy 2>/dev/null || true
      docker run -d --name omniroute --restart unless-stopped --stop-timeout 40 --network omni \
        --memory=1500m --env-file .env -v omniroute-data:/app/data diegosouzapw/omniroute:latest
      docker run -d --name caddy --restart unless-stopped --network omni -p 80:80 -p 443:443 \
        -v /opt/omniroute/Caddyfile:/etc/caddy/Caddyfile:ro -v caddy-data:/data caddy:2
runcmd:
  - systemctl enable --now docker
  - /opt/omniroute/setup.sh
CLOUDINIT

echo ">> Opretter VM $VM ($SIZE) – tager 2-4 minutter"
az vm create -g "$RG" -n "$VM" --image Ubuntu2404 --size "$SIZE" \
  --admin-username azureuser --generate-ssh-keys --nsg-rule NONE \
  --public-ip-sku Standard --public-ip-address-dns-name "$DNS" \
  --os-disk-size-gb 64 --storage-sku Premium_LRS \
  --custom-data "$CI" -o none
rm -f "$CI"

echo ">> Åbner kun port 80 og 443 (ingen SSH udefra)"
az vm open-port -g "$RG" -n "$VM" --port 80,443 --priority 1010 -o none

echo ">> Venter på at OmniRoute starter (op til 10 min)"
for i in $(seq 1 60); do
  if curl -fsS -o /dev/null --max-time 5 "https://${FQDN}/" 2>/dev/null; then OK=1; break; fi
  sleep 10
done

echo
echo "================================================================"
echo " OmniRoute-adresse:  https://${FQDN}"
echo " API til agenter:    https://${FQDN}/v1"
echo " Dashboard-kode hentes med kommandoen herunder (gem den i din password-manager):"
echo "   az vm run-command invoke -g $RG -n $VM --command-id RunShellScript --scripts 'cat /opt/omniroute/dashboard-password.txt' --query 'value[0].message' -o tsv"
[ "${OK:-0}" = 1 ] || echo " (Siden svarede ikke endnu – vent 5 min og åbn adressen igen.)"
echo " Slet ALT igen:  az group delete -n $RG --yes"
echo "================================================================"
