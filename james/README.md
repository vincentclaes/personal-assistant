# James: recovered AWS project

Recovered on **2026-09-24** from the live `openclaw-james` host and AWS APIs.
This directory is the project home for the current assistant. The Python/ECS
application in the repository root is an older implementation.

## Retired on 2026-12-15

James's Lightsail instance, static IP and unused SSH key were deleted after
verifying an encrypted local backup. The daily availability check was removed.
See [backup and restore](BACKUP-RESTORE.md) and the
[retirement record](inventory/retirement.json). Private state is in the ignored
`private/backups/20261215T073739Z/` directory, with its key stored separately.
A Git clone contains neither the private archive nor the key.

The host details and operational commands below are historical. Recreate the
SSH key dependency and review a new deployment plan before any future rebuild.

## Historical target

| Item                   | Observed value                                             |
| ---------------------- | ---------------------------------------------------------- |
| AWS profile / account  | `vincent` / `077590795309`                                 |
| Region / zone          | `eu-west-1` / `eu-west-1a`                                 |
| Lightsail instance     | `openclaw-james`                                           |
| Static IPv4 / SSH user | `3.248.98.174` / `ubuntu`                                  |
| Blueprint / bundle     | `ubuntu_22_04` / `micro_3_0`                               |
| Capacity               | 2 vCPUs, 1 GiB RAM, 40 GB disk, 2 GiB swap                 |
| OpenClaw               | `2026.5.7`, CLI build `eeef486`                            |
| Node / npm             | `22.23.2` / `10.9.8`                                       |
| Active browser         | `/usr/bin/chromium`, `152.0.7977.75`                       |
| Service / user         | `openclaw.service` / `openclaw`                            |
| State / workspace      | `/home/openclaw/.openclaw` / its `workspace/` subdirectory |
| Model                  | Bedrock `eu.anthropic.claude-sonnet-4-6`                   |

`inventory/aws.json` and `inventory/runtime.json` record the evidence and capture
time. AWS key `openclaw-james-ssh` is an existing dependency; no private key was
recovered into the repository. This is **not** `rescope-personal-assistant`.

## Recovered contents

- `config/`: live configuration converted to secret-free examples, systemd unit,
  AWS region configuration, and private credential/environment templates.
- `workspace/`: recovered AGENTS, SOUL, IDENTITY, and HEARTBEAT files. TOOLS is
  a generic example; personal schedules and account details remain in the
  encrypted backup. The former macOS Keychain setup does not establish that
  those integrations work on a replacement Ubuntu host.
- `host/bootstrap-original.sh`: the original user bootstrap recovered from
  cloud-init, excluding AWS's injected SSH certificate-authority setup. This is
  historical evidence, **not a current rebuild script**: it installs Node 20 and
  an unpinned OpenClaw, while the live release requires Node >=22.14.0.
- `host/sudoers-openclaw`: the observed sudo policy, retained as evidence.
- `patches/session-memory/HOOK.md`: the release-matched hook metadata restored
  during the earlier memory repair. It matches the published 2026.5.7 file.
- `infra/`: isolated Terraform resources and declarative imports for the
  instance, static IP, and attachment; an optional firewall resource; and a
  provider lockfile.

OpenClaw is installed from the public npm package, not from a host Git checkout.
All 9,024 compared installed package files match the checksum-verified npm
release. The host omits 684 upstream files, mostly documentation; the inventory
records the actual count and extension breakdown. No custom workspace scripts,
skills, or extensions were found. The npm tarball URL and SHA-512 integrity in
the runtime inventory preserve code provenance without vendoring the runtime.
Dependency contents were not compared wholesale; both `sqlite-vec` and its
Linux x64 binary were separately verified at `0.1.9`.

## Historical infrastructure adoption

The import blocks were removed after retirement because these AWS resources
no longer exist. The adoption commands and expected import plan below describe
the original recovery only. Future provisioning uses the retained resource
definitions and a reviewed creation plan.

Use Terraform >=1.5. On the recovery laptop, `/opt/homebrew/bin/terraform` is
1.15.3; the `terraform` first on PATH is an older 1.4.7.

```sh
aws --profile vincent sts get-caller-identity
aws --profile vincent --region eu-west-1 lightsail get-instance \
  --instance-name openclaw-james
/opt/homebrew/bin/terraform -chdir=james/infra init
/opt/homebrew/bin/terraform -chdir=james/infra validate
/opt/homebrew/bin/terraform -chdir=james/infra plan
```

Run these from the repository root. On other machines, use your Terraform >=1.5
binary. The initial expected plan is **3 imports, 0 additions, 0 changes,
0 deletions**. Review every plan before adoption. The recovery did not run apply
or import resources into persistent state. Do not apply a plan with unexpected
changes or replacements.

AWS provider 6.37.0 does not support importing `aws_lightsail_instance_public_ports`.
The captured firewall is therefore defined behind `manage_firewall = false`.
Enabling it proposes one resource creation that writes the existing port rules;
it needs a separately reviewed apply. Do not mistake that operation for a
read-only import. Once adopted, keep it enabled; `prevent_destroy` blocks removal.

The root uses local state, kept out of Git, and never touches the legacy ECS
backend. Before ongoing team use, choose a dedicated protected backend and
migrate this root's state explicitly. The shared IAM user and existing Lightsail
SSH key pair are dependencies, not resources managed by this root. There were
no manual or automatic Lightsail snapshots at capture time.

The resource/import syntax follows the HashiCorp documentation for
[instances](https://registry.terraform.io/providers/hashicorp/aws/6.37.0/docs/resources/lightsail_instance),
[ports](https://registry.terraform.io/providers/hashicorp/aws/6.37.0/docs/resources/lightsail_instance_public_ports),
and [static IP attachments](https://registry.terraform.io/providers/hashicorp/aws/6.37.0/docs/resources/lightsail_static_ip_attachment).

## Host recovery and private state

This repository captures configuration and infrastructure, not a full disaster
recovery backup. The current disk remains the source for private credentials,
`workspace/USER.md`, `workspace/MEMORY.md`, `workspace/memory/`,
`agents/main/sessions/`, the memory SQLite database, channel/auth/device state,
and browser profiles. Preserve these in a protected backup before any rebuild.
Do not copy them into Git. `james/private/` is ignored for temporary private
material, but ignoring a directory is not encryption or a backup strategy.

For a future explicitly authorized rebuild:

1. Back up the private state and AWS credentials securely. Keep the original
   instance intact until recovery is verified. Stop the old Telegram poller
   before starting another with the same bot token.
2. Provision the infrastructure separately from host software. The Terraform
   root intentionally has no `user_data`; importing it does not install software.
   Restore/reuse the existing SSH key pair or supply a reviewed replacement.
3. Install Node 22 meeting the package engine requirement. The observed package
   was `22.23.2-1nodesource1` from NodeSource `node_22.x`. Install the pinned
   OpenClaw `2026.5.7` npm release and verify its recorded integrity. The binary
   and service expect the `/usr/local` installation prefix.
4. Restore a working native Chromium at `/usr/bin/chromium`. The active package
   was `152.0.7977.75-1xtradeb1.2204.1` from the XtraDeb apps PPA. A separate Snap
   Chromium is installed but is not the configured executable. Old apt versions
   may no longer be available; an equivalent rebuilt host needs fresh browser
   verification rather than an assumption of bit-for-bit reproducibility.
5. Create user/group `openclaw`, restore private state and the `.aws` directory,
   and set ownership to `openclaw:openclaw`. Credential files must be mode 0600.
   Restore the 2 GiB `/swapfile` and `/swapfile none swap sw 0 0` fstab entry.
6. Use `config/openclaw.json.example` as the configuration, retaining its
   `${VARIABLE}` placeholders. Populate the matching variables from private
   values in `service-env/openclaw.env` (0600). The unit example reads this file;
   the original live unit instead embedded its Telegram token. This template
   conversion has not been installed on the host.
7. Preserve the live workspace's private files. Copy recovered workspace files
   only when restoring missing files, not over newer live instructions. Restore
   `patches/session-memory/HOOK.md` only if the pinned installation is missing
   `dist/bundled/session-memory/HOOK.md`. Verify `sqlite-vec-linux-x64@0.1.9` is
   present and that the memory database belongs to `openclaw`.
8. Install the reviewed service unit, validate configuration with the same
   environment, and only then start the service. Check gateway, Telegram,
   browser, hooks, and fresh-session memory recall separately. Starting a
   replacement host and sending a Telegram test are deployment actions; neither
   was performed during this capture.

The stored sudo policy permits unrestricted passwordless sudo. The gateway
configuration enables elevated tools for the owner and Chromium `noSandbox`.
The runtime authenticates to Bedrock as your shared IAM user `vincent`, with
`AdministratorAccess` and inline policy `bedrock-allow-all`. These are observed
settings, not a newly designed security model; changing them is separate work.

## Operations and observations

The firewall currently allows TCP 22 and 18789 from all IPv4/IPv6 addresses.
OpenClaw actually listens on loopback 18789; browser control and CDP listen on
loopback 18791 and 18800. The optional Terraform firewall mirrors these rules.
To reach the gateway, use an authenticated SSH tunnel rather than assuming the public port
serves it:

```sh
ssh -N -L 18789:127.0.0.1:18789 ubuntu@3.248.98.174
```

Use your existing authorized key. AWS's `get-instance-access-details` can issue
short-lived SSH credentials; keep those private and remove them after use.

Read-only host checks:

```sh
sudo systemctl is-active openclaw
sudo -u openclaw env HOME=/home/openclaw openclaw config validate --json
sudo -u openclaw env HOME=/home/openclaw openclaw health --json --timeout 30000
sudo -u openclaw env HOME=/home/openclaw openclaw memory status --json
sudo -u openclaw env HOME=/home/openclaw openclaw hooks list
sudo journalctl -u openclaw --since '30 minutes ago' --no-pager
```

These commands work with the current host's inline configuration. After
installing the template, supply its three private environment variables to CLI
checks too; a systemd `EnvironmentFile` does not populate interactive shells.

On the live host at capture time, the service was active and configuration
validation passed. The health response had top-level `ok: true`, but Telegram
reported `running: false`, `connected: false`, and
`lastError: channel stop timed out after 5000ms`. Do not treat the top-level flag
as proof that messaging works. Recovery of that channel is outside this capture;
no service restart, credentials change, or test message was performed.

Follow-up recovery on 2026-09-24 at 12:35 UTC: after the user reported no replies,
the logs showed stalled Telegram polling, delayed event-loop timers, and failed
automatic channel restarts. Direct Telegram API checks succeeded and showed two
pending updates. Restarting only `openclaw.service` restored polling with
`running: true`, `connected: true`, and `lastError: null`; the pending count fell
to zero, and new inbound messages generated assistant responses. No configuration
or infrastructure was changed. The underlying cause of the earlier event-loop
stall is not established; the service restart is a recovery, not a proven fix
for recurrence.

### Network recovery, 2026-11-02

SSH timed out because `systemd-networkd` left `ens5` failed after
`Could not set route: Connection timed out`. The logs show this on October 25
and November 2; the failed connection did not recover before reboot. OpenClaw
then repeatedly exited with `ENETUNREACH` when connecting to Telegram.
This matches the failure described in
[systemd issue 25441](https://github.com/systemd/systemd/issues/25441).
The reason the route update timed out is still unknown.

After reboot restored access, the host received `host/james-network-recover`
as `/usr/local/sbin/james-network-recover` (root-owned, 0755), plus the matching
service and timer from `config/` in `/etc/systemd/system/` (root-owned, 0644).
The enabled timer checks once per minute and runs `networkctl reconfigure ens5`
only when `networkctl` reports `SetupState: failed`. Healthy and initializing
connections are untouched; an unreadable status causes no network change.
This is automatic recovery for the observed failure, not an upstream software
fix or a general connectivity monitor. It does not restart SSH or OpenClaw.

Verification: three decision-logic tests and host unit validation passed. The
enabled timer completed healthy checks without changing the link. SSH worked
over IPv4 and IPv6, AWS instance/system checks passed, OpenClaw configuration
was valid, and Telegram reported running/connected with no last error. An
isolated agent turn returned `JAMES_HEALTH_OK` without external delivery.
A real network failure was not deliberately induced; failed-state handling
was tested with simulated status data.

Check or disable the recovery:

```sh
sudo systemctl status james-network-recover.timer
sudo journalctl -u james-network-recover.service --since '1 day ago' --no-pager
sudo systemctl disable --now james-network-recover.timer
```

For an authorized rebuild, install the three files at those paths, run
`systemd-analyze verify` on the units, then `systemctl daemon-reload` and
`systemctl enable --now james-network-recover.timer`. Test the decision logic
locally with `python3 -m unittest discover -s james/host -p test_network_recovery.py`.

The September 21 memory settings remain present: searchable sessions and notes,
idle reset, compaction memory flush, startup context, one-year transcript
retention, and a 40-message session-memory hook. Earlier successful recall is
historical evidence; this capture did not run a model-driven recall test.

## Recovery verification

On 2026-09-24, Terraform formatting and validation passed with Terraform 1.15.3
and AWS provider 6.37.0. The saved default plan was inspected programmatically:
all three resources are imports with `no-op` actions. The opt-in firewall plan
contains exactly one creation and matches the captured port rules. No plan was
applied. The configuration example was validated with dummy environment values
using the installed OpenClaw release in a temporary file, then removed. JSON
parsing, original bootstrap shell syntax, Git ignore rules, and credential-pattern
checks passed. The legacy Python application was not changed or exercised.
