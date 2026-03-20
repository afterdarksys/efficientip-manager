import click
import sys
import yaml
import logging
from .config_loader import load_config
from .api import SolidServerClient
from .audit import setup_audit_logging, log_action, get_credentials
from .schema import EIPConfig

# Initialize Logging
setup_audit_logging()
logger = logging.getLogger("eip_cli")

@click.group()
def cli():
    """EfficientIP Management CLI"""
    pass

@cli.command()
@click.argument('config_file', type=click.Path(exists=True))
def validate(config_file):
    """Validate the YAML configuration file."""
    try:
        config = load_config(config_file)
        click.echo(click.style(f"Configuration {config_file} is valid!", fg='green'))
        log_action("VALIDATE", f"Config {config_file} validated successfully")
    except Exception as e:
        click.echo(click.style(f"Validation failed: {e}", fg='red'))
        log_action("VALIDATE_FAIL", f"Config {config_file} failed validation: {e}")
        sys.exit(1)

@cli.command()
@click.argument('config_file', type=click.Path(exists=True))
@click.option('--dry-run', is_flag=True, help="Simulate changes without applying them.")
def apply(config_file, dry_run):
    """Apply the configuration to the EfficientIP SOLIDserver."""
    
    # 1. Load Config
    try:
        config = load_config(config_file)
    except Exception as e:
        click.echo(click.style(f"Error loading config: {e}", fg='red'))
        sys.exit(1)

    # 2. Get Credentials & Connect
    try:
        host, user, password, verify_ssl = get_credentials()
        client = SolidServerClient(host, user, password, verify_ssl)
    except ValueError as e:
        click.echo(click.style(str(e), fg='red'))
        sys.exit(1)

    click.echo(f"Processing config version {config.version}...")
    log_action("APPLY_START", f"Started apply for {config_file} (Dry-Run: {dry_run})")

    # 3. Process DNS Zones
    for zone in config.dns_zones:
        try:
            # Check if exists (Naive check, real impl should cache list)
            # For simplicity, we assume create logic handles "exists" or we check explicitly
            # Here we will try to list and filter, or just try to create and catch error
            # Better approach: Get list once
            
            # Since we don't have a live API, we'll simulate the "idempotency" logic
            # In a real scenario, we'd fetch all zones first to minimize API calls.
            
            if dry_run:
                click.echo(f"[DRY-RUN] Ensure DNS Zone: {zone.name} ({zone.type})")
            else:
                # Logic: Check if exists, if not create. If exists, update (not impl here).
                # Simplified: Try create, ignore if exists error (or handle 409)
                try:
                    client.create_dns_zone(zone.name, zone.type)
                    click.echo(click.style(f"Created DNS Zone: {zone.name}", fg='green'))
                    log_action("CREATE_DNS_ZONE", f"Created zone {zone.name}")
                except Exception as e:
                    # In a real implementation, inspect 'e' to see if it's "Already exists"
                    click.echo(click.style(f"Failed to create zone {zone.name} (might exist): {e}", fg='yellow'))
        except Exception as e:
             click.echo(click.style(f"Error processing zone {zone.name}: {e}", fg='red'))

    # 4. Process DHCP Scopes
    for scope in config.dhcp_scopes:
        try:
            if dry_run:
                click.echo(f"[DRY-RUN] Ensure DHCP Scope: {scope.name} ({scope.subnet})")
            else:
                try:
                    client.create_dhcp_scope(scope.name, str(scope.subnet), str(scope.range_start), str(scope.range_end))
                    click.echo(click.style(f"Created DHCP Scope: {scope.name}", fg='green'))
                    log_action("CREATE_DHCP_SCOPE", f"Created scope {scope.name}")
                except Exception as e:
                    click.echo(click.style(f"Failed to create scope {scope.name}: {e}", fg='yellow'))
        except Exception as e:
             click.echo(click.style(f"Error processing scope {scope.name}: {e}", fg='red'))

    log_action("APPLY_COMPLETE", "Finished applying configuration")

@cli.command()
@click.argument('output_file', type=click.Path())
def init(output_file):
    """Create a sample configuration file."""
    sample = {
        "version": "1.0",
        "dns": [
            {
                "name": "example.com",
                "type": "master",
                "records": [
                    {"name": "www", "type": "A", "value": "192.168.1.10"}
                ]
            }
        ],
        "dhcp": [
            {
                "name": "Office_Network",
                "subnet": "192.168.10.0/24",
                "range_start": "192.168.10.100",
                "range_end": "192.168.10.200",
                "options": {"routers": "192.168.10.1"}
            }
        ],
        "ipam": []
    }
    with open(output_file, 'w') as f:
        yaml.dump(sample, f, default_flow_style=False)
    click.echo(f"Sample config created at {output_file}")
    log_action("INIT", f"Created sample config at {output_file}")

if __name__ == '__main__':
    cli()
