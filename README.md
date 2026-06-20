# mcp-raspi

MCP server for deploying to a Raspberry Pi.

## Install

```sh
uv sync
cp .env.example .env
```

Edit `.env`: set `MCP_HOST` to your WireGuard IP (`ip -4 addr show wg0`) and `MCP_PROJECT_PATH` to your deployment repo checkout.

## Run (foreground / dev)

```sh
uv run python -m src.main
```

## Production (systemd)

```sh
sudo install -m 644 systemd/mcp-raspi.service /etc/systemd/system/
```

Edit `/etc/systemd/system/mcp-raspi.service`: replace `<raspi-user>` and `<install-path>` placeholders.

The `KUBECONFIG` line points kubectl at kubeconfig (`~/.kube/config`). Under systemd, `HOME` is not set by default, so kubectl can't find it without this. Ensure `~/.kube/config` exists and is owned by your user (see the k8s README for setup).

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now mcp-raspi
```

Logs:

```sh
journalctl -u mcp-raspi -f
```

## MCP Inspector

```sh
npx -y @modelcontextprotocol/inspector
```

## Raspi deploy latest mcp server changes

```sh
git pull
uv sync
sudo systemctl restart mcp-raspi
journalctl -u mcp-raspi -f
```
