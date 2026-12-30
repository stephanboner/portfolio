# Deploy the portfolio

Run the app on a Linux VM with Docker Compose. Caddy handles HTTPS. Publish content from your laptop over SSH and serve images from Azure Blob Storage.

## 1. Prepare Azure and your laptop

1. [Create an Azure account](https://azure.microsoft.com/free/) and select an active subscription. In the portal, create a resource group and a dedicated Standard LRS storage account (StorageV2).
2. Create a container named `projects`. For public portfolio images, [allow anonymous blob access](https://learn.microsoft.com/azure/storage/blobs/anonymous-read-access-configure) on the account and select **Blob** on this container. Anyone with a blob URL can read it. Keep private files elsewhere.
3. Under the container’s **Access control (IAM)**, assign **Storage Blob Data Contributor** to the identity that publishes content.
4. Install Git, Make, OpenSSH, [uv](https://docs.astral.sh/uv/) and the Azure CLI. Run `az login` and confirm the subscription with `az account show -o table`.

In your local repository, copy `.env.example` to `.env` if needed. Set these values using the account's Blob endpoint.

```dotenv
AZURE_STORAGE_ACCOUNT_URL=https://<account>.blob.core.windows.net
AZURE_STORAGE_CONTAINER=projects
```

## 2. Deploy on the VM

Install Git, Docker Engine and Compose v2. Allow public TCP ports 80 and 443. Restrict SSH to your management network. Keep PostgreSQL private.

```sh
git clone https://github.com/stephanboner/portfolio.git
cd portfolio
sudo docker network inspect portfolio_proxy >/dev/null 2>&1 || sudo docker network create portfolio_proxy
```

Create a separate server `.env` in the repository root with permissions `600`. Replace every placeholder. Keep both environment files out of Git.

```dotenv
PORTFOLIO_ADMIN_PASSWORD=<unique-random-password>
PORTFOLIO_READER_PASSWORD=<different-random-password>
VITE_IMAGE_BASE_URL=https://<account>.blob.core.windows.net/projects
```

Run these commands from the server repository root. Stop on any error.

```sh
portfolio() { sudo docker compose -f compose.production.yaml "$@"; }
portfolio config --quiet
portfolio build backend frontend
portfolio up -d --wait postgres
portfolio run --rm migrate
portfolio up -d --wait backend frontend
portfolio ps
```

For updates, back up PostgreSQL, run `git pull --ff-only` and repeat the block. Rebuild the frontend whenever the image URL changes. The reader setup runs only on a fresh database volume.

## 3. Connect the domain

Point the domain’s A record at the VM’s public IPv4 address. Add a CNAME for `www` pointing to the domain. Only publish AAAA records if IPv6 reaches Caddy.

In the Caddy Compose file, keep its existing networks and add `portfolio_proxy` to the Caddy service. Declare it under top-level `networks` with `external: true`. Add these blocks to the Caddyfile, replacing both domain names.

```caddyfile
example.com {
    reverse_proxy portfolio-web:8080
}

www.example.com {
    redir https://example.com{uri} permanent
}
```

Apply the Caddy Compose changes and reload the Caddyfile. On a fresh VM, use the [Caddy Docker Compose guide](https://caddyserver.com/docs/running#docker-compose) to set up the proxy first.

```sh
curl -fsS https://example.com/api/health/db
curl -fsS https://example.com/api/projects
```

An empty project list is expected before the first import.

## 4. Publish from your laptop

Check that `deploy/` contains `production.py`, `production.mk` and `importer.sql`, and that the root Makefile includes `include deploy/production.mk`. Keep real content in `../portfolio-content` using the [example layout](examples/content/).

Use a trusted SSH destination with port forwarding and non-interactive sudo for the script’s Docker commands. Verify the host key on first connection. From the local repository root, run

```sh
export PORTFOLIO_SSH=user@your-vm
ssh "$PORTFOLIO_SSH" true
make production-setup    # Once per fresh database. Repeating resets the importer password.
make production-preview  # Review changes. Rolls back database writes and skips uploads.
make production-apply    # Type APPLY and enter the importer password.
```

For content updates, repeat preview and apply. Check the public project list and images. To hide a project, set `is_published: false` and apply again. Removing YAML leaves existing records intact. Database rollback cannot remove uploaded blobs.

## Moving to Azure

An Azure VM can use the same setup. The script forwards local port `15432` to `portfolio-prod-postgres-1` on `portfolio-prod_database`. Keep those Compose names. With Azure Container Apps and managed PostgreSQL, replace Docker discovery, role provisioning and the tunnel with a database connection from a trusted network. The content importer can be reused.
