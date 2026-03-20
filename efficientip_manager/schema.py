from typing import List, Optional, Literal
from pydantic import BaseModel, Field, IPvAnyAddress, IPvAnyNetwork

class DNSRecord(BaseModel):
    name: str = Field(..., description="Record name (e.g., 'www')")
    type: Literal["A", "AAAA", "CNAME", "TXT", "MX", "NS", "PTR", "SRV"] = Field(..., description="Record type")
    ttl: int = Field(3600, description="Time to Live")
    value: str = Field(..., description="Record value")

class DNSZone(BaseModel):
    name: str = Field(..., description="Zone name (e.g., 'example.com')")
    type: Literal["master", "slave", "forward"] = Field("master", description="Zone type")
    records: List[DNSRecord] = Field(default_factory=list, description="List of DNS records")

class DHCPScope(BaseModel):
    subnet: IPvAnyNetwork = Field(..., description="Subnet CIDR")
    name: str = Field(..., description="Scope name")
    range_start: IPvAnyAddress = Field(..., description="Start IP of the range")
    range_end: IPvAnyAddress = Field(..., description="End IP of the range")
    options: dict = Field(default_factory=dict, description="DHCP options (e.g., gateway, dns servers)")

class IPAMSubnet(BaseModel):
    address: IPvAnyNetwork = Field(..., description="Subnet address")
    name: str = Field(..., description="Subnet name")
    vlan_id: Optional[int] = Field(None, description="VLAN ID")
    location: Optional[str] = Field(None, description="Physical location")

class EIPConfig(BaseModel):
    version: str = Field("1.0", description="Config version")
    dns_zones: List[DNSZone] = Field(default_factory=list, alias="dns")
    dhcp_scopes: List[DHCPScope] = Field(default_factory=list, alias="dhcp")
    ipam_subnets: List[IPAMSubnet] = Field(default_factory=list, alias="ipam")

    class Config:
        populate_by_name = True
