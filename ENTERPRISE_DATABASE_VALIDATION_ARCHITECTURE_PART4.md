# Enterprise Database Validation Platform - Part 4
## Sections 8-9: Security Architecture and Database Connection Visualization

---

<a name="section-8-security-architecture"></a>
# SECTION 8 – SECURITY ARCHITECTURE

## 8.1 Security Overview

**Enterprise security is paramount for a database validation platform that handles:**
- Production database credentials
- Sensitive data (PII, financial, healthcare)
- Cross-database access
- Multi-tenant operations

### 8.1.1 Security Principles

```yaml
Security Principles:
  1. Zero Trust Architecture: Never trust, always verify
  2. Defense in Depth: Multiple layers of security controls
  3. Least Privilege: Minimum necessary permissions
  4. Encryption Everywhere: Data at rest, in transit, in memory
  5. Audit Everything: Immutable audit trails
  6. Fail Secure: Default-deny, fail-closed
```

### 8.1.2 Threat Model

| Threat | Risk Level | Mitigation |
|--------|-----------|------------|
| **Credential Theft** | CRITICAL | Vault-based secrets, no plaintext storage |
| **SQL Injection** | CRITICAL | Parameterized queries, input validation |
| **Data Exfiltration** | HIGH | Column-level encryption, audit logging |
| **Privilege Escalation** | HIGH | RBAC, ABAC, least privilege |
| **Man-in-the-Middle** | HIGH | Mutual TLS, certificate pinning |
| **Insider Threat** | MEDIUM | Audit trails, anomaly detection |
| **DDoS** | MEDIUM | Rate limiting, circuit breakers |

## 8.2 Secrets Management

### 8.2.1 HashiCorp Vault Integration

```python
import hvac
from typing import Optional, Dict
import os

class VaultClient:
    """HashiCorp Vault client for secrets management"""
    
    def __init__(self, vault_url: str, auth_method: str = "token"):
        self.vault_url = vault_url
        self.auth_method = auth_method
        self.client = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Vault client with authentication"""
        self.client = hvac.Client(url=self.vault_url)
        
        if self.auth_method == "token":
            # Token-based auth (for dev/testing)
            token = os.getenv("VAULT_TOKEN")
            self.client.token = token
        
        elif self.auth_method == "approle":
            # AppRole auth (for production)
            role_id = os.getenv("VAULT_ROLE_ID")
            secret_id = os.getenv("VAULT_SECRET_ID")
            
            auth_response = self.client.auth.approle.login(
                role_id=role_id,
                secret_id=secret_id
            )
            self.client.token = auth_response['auth']['client_token']
        
        elif self.auth_method == "kubernetes":
            # Kubernetes auth (for k8s deployments)
            with open('/var/run/secrets/kubernetes.io/serviceaccount/token', 'r') as f:
                jwt = f.read()
            
            role = os.getenv("VAULT_K8S_ROLE")
            auth_response = self.client.auth.kubernetes.login(
                role=role,
                jwt=jwt
            )
            self.client.token = auth_response['auth']['client_token']
        
        # Verify authentication
        if not self.client.is_authenticated():
            raise Exception("Failed to authenticate with Vault")
    
    def read_secret(self, path: str) -> Dict:
        """
        Read secret from Vault
        
        Example:
            path = "database/oracle/production/credentials"
            returns = {"username": "admin", "password": "...", "host": "..."}
        """
        try:
            response = self.client.secrets.kv.v2.read_secret_version(
                path=path,
                mount_point='secret'
            )
            return response['data']['data']
        except Exception as e:
            raise Exception(f"Failed to read secret from Vault: {str(e)}")
    
    def write_secret(self, path: str, data: Dict):
        """
        Write secret to Vault
        """
        try:
            self.client.secrets.kv.v2.create_or_update_secret(
                path=path,
                secret=data,
                mount_point='secret'
            )
        except Exception as e:
            raise Exception(f"Failed to write secret to Vault: {str(e)}")
    
    def delete_secret(self, path: str):
        """Delete secret from Vault"""
        try:
            self.client.secrets.kv.v2.delete_metadata_and_all_versions(
                path=path,
                mount_point='secret'
            )
        except Exception as e:
            raise Exception(f"Failed to delete secret from Vault: {str(e)}")
    
    def rotate_secret(self, path: str, new_password: str):
        """
        Rotate database password
        1. Update password in database
        2. Update password in Vault
        3. Verify new password works
        """
        # Read existing secret
        secret = self.read_secret(path)
        old_password = secret['password']
        
        try:
            # Update in Vault
            secret['password'] = new_password
            secret['rotated_at'] = datetime.utcnow().isoformat()
            secret['rotated_by'] = 'system'
            self.write_secret(path, secret)
            
            # Verify new password works
            # (Implementation depends on database type)
            
            return True
        except Exception as e:
            # Rollback on failure
            secret['password'] = old_password
            self.write_secret(path, secret)
            raise Exception(f"Failed to rotate secret: {str(e)}")
    
    def get_database_credentials(self, db_identifier: str) -> Dict:
        """
        Get database credentials from Vault
        
        Args:
            db_identifier: e.g., "oracle-prod-hr", "postgres-dev-analytics"
        
        Returns:
            {"host": "...", "port": 1521, "username": "...", "password": "..."}
        """
        path = f"database/{db_identifier}/credentials"
        return self.read_secret(path)
```

### 8.2.2 AWS Secrets Manager Integration

```python
import boto3
import json
from botocore.exceptions import ClientError

class AWSSecretsManager:
    """AWS Secrets Manager client"""
    
    def __init__(self, region_name: str = "us-east-1"):
        self.client = boto3.client('secretsmanager', region_name=region_name)
    
    def get_secret(self, secret_name: str) -> Dict:
        """Get secret from AWS Secrets Manager"""
        try:
            response = self.client.get_secret_value(SecretId=secret_name)
            
            if 'SecretString' in response:
                return json.loads(response['SecretString'])
            else:
                # Binary secret
                return {"binary": response['SecretBinary']}
        
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceNotFoundException':
                raise Exception(f"Secret {secret_name} not found")
            elif e.response['Error']['Code'] == 'InvalidRequestException':
                raise Exception(f"Invalid request for secret {secret_name}")
            else:
                raise e
    
    def create_secret(self, secret_name: str, secret_value: Dict):
        """Create new secret"""
        try:
            self.client.create_secret(
                Name=secret_name,
                SecretString=json.dumps(secret_value)
            )
        except ClientError as e:
            raise Exception(f"Failed to create secret: {str(e)}")
    
    def rotate_secret(self, secret_name: str):
        """Trigger automatic rotation"""
        try:
            self.client.rotate_secret(SecretId=secret_name)
        except ClientError as e:
            raise Exception(f"Failed to rotate secret: {str(e)}")
```

### 8.2.3 Azure Key Vault Integration

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

class AzureKeyVault:
    """Azure Key Vault client"""
    
    def __init__(self, vault_url: str):
        credential = DefaultAzureCredential()
        self.client = SecretClient(vault_url=vault_url, credential=credential)
    
    def get_secret(self, secret_name: str) -> str:
        """Get secret from Azure Key Vault"""
        try:
            secret = self.client.get_secret(secret_name)
            return secret.value
        except Exception as e:
            raise Exception(f"Failed to get secret: {str(e)}")
    
    def set_secret(self, secret_name: str, secret_value: str):
        """Set secret in Azure Key Vault"""
        try:
            self.client.set_secret(secret_name, secret_value)
        except Exception as e:
            raise Exception(f"Failed to set secret: {str(e)}")
```

## 8.3 Encryption

### 8.3.1 Encryption at Rest

```python
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import base64
import os

class EncryptionManager:
    """Manage encryption at rest using AES-256"""
    
    def __init__(self, master_key: Optional[bytes] = None):
        if master_key:
            self.master_key = master_key
        else:
            # Retrieve from environment or Vault
            self.master_key = self._get_master_key()
        
        self.fernet = Fernet(self.master_key)
    
    def _get_master_key(self) -> bytes:
        """Get or generate master encryption key"""
        key_path = os.getenv("ENCRYPTION_KEY_PATH", "./.encryption_key")
        
        if os.path.exists(key_path):
            with open(key_path, 'rb') as f:
                return f.read()
        else:
            # Generate new key
            key = Fernet.generate_key()
            with open(key_path, 'wb') as f:
                f.write(key)
            return key
    
    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext using AES-256"""
        encrypted = self.fernet.encrypt(plaintext.encode())
        return base64.b64encode(encrypted).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt ciphertext"""
        encrypted = base64.b64decode(ciphertext.encode())
        decrypted = self.fernet.decrypt(encrypted)
        return decrypted.decode()
    
    def encrypt_file(self, input_path: str, output_path: str):
        """Encrypt file"""
        with open(input_path, 'rb') as f:
            plaintext = f.read()
        
        encrypted = self.fernet.encrypt(plaintext)
        
        with open(output_path, 'wb') as f:
            f.write(encrypted)
    
    def decrypt_file(self, input_path: str, output_path: str):
        """Decrypt file"""
        with open(input_path, 'rb') as f:
            ciphertext = f.read()
        
        decrypted = self.fernet.decrypt(ciphertext)
        
        with open(output_path, 'wb') as f:
            f.write(decrypted)

class ColumnLevelEncryption:
    """Column-level encryption for sensitive data"""
    
    def __init__(self, encryption_manager: EncryptionManager):
        self.encryption_manager = encryption_manager
    
    def encrypt_column(self, dataframe, column_name: str) -> None:
        """Encrypt column in-place"""
        dataframe[column_name] = dataframe[column_name].apply(
            lambda x: self.encryption_manager.encrypt(str(x)) if x is not None else None
        )
    
    def decrypt_column(self, dataframe, column_name: str) -> None:
        """Decrypt column in-place"""
        dataframe[column_name] = dataframe[column_name].apply(
            lambda x: self.encryption_manager.decrypt(x) if x is not None else None
        )
```

### 8.3.2 Encryption in Transit (TLS)

```python
import ssl
import certifi

class TLSConfig:
    """TLS configuration for database connections"""
    
    @staticmethod
    def create_ssl_context(
        ca_cert_path: Optional[str] = None,
        client_cert_path: Optional[str] = None,
        client_key_path: Optional[str] = None,
        verify_mode: str = "CERT_REQUIRED"
    ) -> ssl.SSLContext:
        """
        Create SSL context for database connections
        
        Args:
            ca_cert_path: Path to CA certificate
            client_cert_path: Path to client certificate (for mutual TLS)
            client_key_path: Path to client key (for mutual TLS)
            verify_mode: CERT_REQUIRED, CERT_OPTIONAL, or CERT_NONE
        """
        context = ssl.create_default_context(
            purpose=ssl.Purpose.SERVER_AUTH,
            cafile=ca_cert_path or certifi.where()
        )
        
        # Set verify mode
        if verify_mode == "CERT_REQUIRED":
            context.verify_mode = ssl.CERT_REQUIRED
        elif verify_mode == "CERT_OPTIONAL":
            context.verify_mode = ssl.CERT_OPTIONAL
        else:
            context.verify_mode = ssl.CERT_NONE
        
        # Configure client certificate (mutual TLS)
        if client_cert_path and client_key_path:
            context.load_cert_chain(
                certfile=client_cert_path,
                keyfile=client_key_path
            )
        
        # Strong cipher suites only
        context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
        
        # TLS 1.3 minimum
        context.minimum_version = ssl.TLSVersion.TLSv1_3
        
        # Check hostname
        context.check_hostname = True
        
        return context

class MutualTLS:
    """Mutual TLS for database connections"""
    
    def __init__(self, ca_cert: str, client_cert: str, client_key: str):
        self.ca_cert = ca_cert
        self.client_cert = client_cert
        self.client_key = client_key
    
    def create_connection_string(self, base_url: str) -> Dict:
        """
        Create connection parameters with mutual TLS
        """
        return {
            "url": base_url,
            "ssl": {
                "ca": self.ca_cert,
                "cert": self.client_cert,
                "key": self.client_key,
                "verify": True
            }
        }
```

## 8.4 Access Control

### 8.4.1 Role-Based Access Control (RBAC)

```python
from enum import Enum
from typing import List, Set
from dataclasses import dataclass

class Permission(Enum):
    # Database permissions
    DATABASE_CONNECT = "database:connect"
    DATABASE_DISCOVER = "database:discover"
    DATABASE_READ = "database:read"
    DATABASE_WRITE = "database:write"
    
    # Validation permissions
    VALIDATION_CREATE = "validation:create"
    VALIDATION_EXECUTE = "validation:execute"
    VALIDATION_VIEW = "validation:view"
    VALIDATION_DELETE = "validation:delete"
    
    # Report permissions
    REPORT_VIEW = "report:view"
    REPORT_DOWNLOAD = "report:download"
    REPORT_SHARE = "report:share"
    
    # Admin permissions
    USER_MANAGE = "user:manage"
    ROLE_MANAGE = "role:manage"
    AUDIT_VIEW = "audit:view"
    SYSTEM_CONFIGURE = "system:configure"

@dataclass
class Role:
    role_id: str
    role_name: str
    permissions: Set[Permission]
    description: str

class RBACManager:
    """Role-Based Access Control manager"""
    
    def __init__(self):
        self.roles = self._initialize_default_roles()
        self.user_roles = {}  # user_id -> List[Role]
    
    def _initialize_default_roles(self) -> Dict[str, Role]:
        """Create default roles"""
        return {
            "admin": Role(
                role_id="admin",
                role_name="Administrator",
                permissions={
                    Permission.DATABASE_CONNECT,
                    Permission.DATABASE_DISCOVER,
                    Permission.DATABASE_READ,
                    Permission.VALIDATION_CREATE,
                    Permission.VALIDATION_EXECUTE,
                    Permission.VALIDATION_VIEW,
                    Permission.VALIDATION_DELETE,
                    Permission.REPORT_VIEW,
                    Permission.REPORT_DOWNLOAD,
                    Permission.REPORT_SHARE,
                    Permission.USER_MANAGE,
                    Permission.ROLE_MANAGE,
                    Permission.AUDIT_VIEW,
                    Permission.SYSTEM_CONFIGURE
                },
                description="Full system access"
            ),
            
            "qa_engineer": Role(
                role_id="qa_engineer",
                role_name="QA Engineer",
                permissions={
                    Permission.DATABASE_CONNECT,
                    Permission.DATABASE_DISCOVER,
                    Permission.DATABASE_READ,
                    Permission.VALIDATION_CREATE,
                    Permission.VALIDATION_EXECUTE,
                    Permission.VALIDATION_VIEW,
                    Permission.REPORT_VIEW,
                    Permission.REPORT_DOWNLOAD
                },
                description="QA team member"
            ),
            
            "business_user": Role(
                role_id="business_user",
                role_name="Business User",
                permissions={
                    Permission.VALIDATION_VIEW,
                    Permission.REPORT_VIEW,
                    Permission.REPORT_DOWNLOAD
                },
                description="View-only access for business users"
            ),
            
            "developer": Role(
                role_id="developer",
                role_name="Developer",
                permissions={
                    Permission.DATABASE_CONNECT,
                    Permission.DATABASE_DISCOVER,
                    Permission.DATABASE_READ,
                    Permission.VALIDATION_CREATE,
                    Permission.VALIDATION_EXECUTE,
                    Permission.VALIDATION_VIEW,
                    Permission.REPORT_VIEW,
                    Permission.REPORT_DOWNLOAD
                },
                description="Development team member"
            ),
            
            "auditor": Role(
                role_id="auditor",
                role_name="Auditor",
                permissions={
                    Permission.VALIDATION_VIEW,
                    Permission.REPORT_VIEW,
                    Permission.REPORT_DOWNLOAD,
                    Permission.AUDIT_VIEW
                },
                description="Audit and compliance team"
            )
        }
    
    def assign_role(self, user_id: str, role_id: str):
        """Assign role to user"""
        if role_id not in self.roles:
            raise ValueError(f"Role {role_id} does not exist")
        
        if user_id not in self.user_roles:
            self.user_roles[user_id] = []
        
        if self.roles[role_id] not in self.user_roles[user_id]:
            self.user_roles[user_id].append(self.roles[role_id])
    
    def revoke_role(self, user_id: str, role_id: str):
        """Revoke role from user"""
        if user_id in self.user_roles:
            self.user_roles[user_id] = [
                r for r in self.user_roles[user_id] if r.role_id != role_id
            ]
    
    def has_permission(self, user_id: str, permission: Permission) -> bool:
        """Check if user has permission"""
        if user_id not in self.user_roles:
            return False
        
        for role in self.user_roles[user_id]:
            if permission in role.permissions:
                return True
        
        return False
    
    def get_user_permissions(self, user_id: str) -> Set[Permission]:
        """Get all permissions for user"""
        permissions = set()
        
        if user_id in self.user_roles:
            for role in self.user_roles[user_id]:
                permissions.update(role.permissions)
        
        return permissions
```

### 8.4.2 Attribute-Based Access Control (ABAC)

```python
from typing import Dict, Any, Callable

@dataclass
class AccessPolicy:
    policy_id: str
    resource_type: str  # "database", "validation", "report"
    action: str  # "read", "write", "execute"
    conditions: List[Callable[[Dict], bool]]
    description: str

class ABACManager:
    """Attribute-Based Access Control manager"""
    
    def __init__(self):
        self.policies = []
    
    def add_policy(self, policy: AccessPolicy):
        """Add access policy"""
        self.policies.append(policy)
    
    def check_access(self, user_attributes: Dict, resource_attributes: Dict, 
                    action: str) -> bool:
        """
        Check if access is allowed based on attributes
        
        Args:
            user_attributes: {"user_id": "...", "department": "QA", "clearance": "high"}
            resource_attributes: {"database": "prod", "schema": "hr", "classification": "pii"}
            action: "read", "write", "execute"
        """
        # Find applicable policies
        applicable_policies = [
            p for p in self.policies 
            if p.action == action and p.resource_type == resource_attributes.get('type')
        ]
        
        # Evaluate policies
        for policy in applicable_policies:
            allowed = True
            context = {**user_attributes, **resource_attributes}
            
            for condition in policy.conditions:
                if not condition(context):
                    allowed = False
                    break
            
            if allowed:
                return True
        
        return False
    
    def create_default_policies(self):
        """Create default ABAC policies"""
        # Policy: Only QA department can access production databases
        self.add_policy(AccessPolicy(
            policy_id="prod_db_qa_only",
            resource_type="database",
            action="read",
            conditions=[
                lambda ctx: ctx.get('department') == 'QA',
                lambda ctx: ctx.get('database') == 'production'
            ],
            description="Production database access limited to QA"
        ))
        
        # Policy: PII data requires high clearance
        self.add_policy(AccessPolicy(
            policy_id="pii_high_clearance",
            resource_type="database",
            action="read",
            conditions=[
                lambda ctx: ctx.get('clearance') in ['high', 'top_secret'],
                lambda ctx: ctx.get('classification') == 'pii'
            ],
            description="PII data requires high clearance level"
        ))
        
        # Policy: Developers cannot access prod during business hours
        self.add_policy(AccessPolicy(
            policy_id="dev_prod_after_hours",
            resource_type="database",
            action="write",
            conditions=[
                lambda ctx: ctx.get('role') == 'developer',
                lambda ctx: ctx.get('database') == 'production',
                lambda ctx: not self._is_business_hours()
            ],
            description="Developers can only write to prod after hours"
        ))
    
    def _is_business_hours(self) -> bool:
        """Check if current time is business hours (9 AM - 5 PM)"""
        from datetime import datetime
        now = datetime.now()
        return 9 <= now.hour < 17
```

## 8.5 PII Detection and Protection

### 8.5.1 PII Detection

```python
import re
from typing import List, Dict
from enum import Enum

class PIIType(Enum):
    SSN = "ssn"
    EMAIL = "email"
    PHONE = "phone"
    CREDIT_CARD = "credit_card"
    ADDRESS = "address"
    NAME = "name"
    DATE_OF_BIRTH = "date_of_birth"
    IP_ADDRESS = "ip_address"
    MEDICAL_RECORD = "medical_record"

@dataclass
class PIIDetectionResult:
    column_name: str
    pii_type: PIIType
    confidence: float
    sample_values: List[str]
    recommendation: str

class PIIDetector:
    """Detect PII in database columns"""
    
    def __init__(self):
        self.patterns = {
            PIIType.SSN: re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
            PIIType.EMAIL: re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            PIIType.PHONE: re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'),
            PIIType.CREDIT_CARD: re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'),
            PIIType.IP_ADDRESS: re.compile(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b')
        }
        
        self.column_name_indicators = {
            PIIType.SSN: ['ssn', 'social_security', 'social_security_number'],
            PIIType.EMAIL: ['email', 'email_address', 'mail'],
            PIIType.PHONE: ['phone', 'telephone', 'mobile', 'phone_number'],
            PIIType.CREDIT_CARD: ['cc', 'credit_card', 'card_number', 'ccn'],
            PIIType.ADDRESS: ['address', 'street', 'addr', 'home_address'],
            PIIType.NAME: ['name', 'first_name', 'last_name', 'full_name'],
            PIIType.DATE_OF_BIRTH: ['dob', 'date_of_birth', 'birth_date', 'birthdate'],
            PIIType.MEDICAL_RECORD: ['mrn', 'medical_record', 'patient_id']
        }
    
    async def scan_table(self, connector: BaseConnector, schema: str, table: str,
                        sample_size: int = 1000) -> List[PIIDetectionResult]:
        """
        Scan table for PII
        """
        results = []
        
        # Get column metadata
        columns = await connector.get_columns(schema, table)
        
        for column in columns:
            col_name = column['column_name'].lower()
            
            # Check column name indicators
            pii_by_name = self._check_column_name(col_name)
            
            # Sample data and check patterns
            query = f"""
                SELECT DISTINCT {column['column_name']}
                FROM {schema}.{table}
                WHERE {column['column_name']} IS NOT NULL
                LIMIT {sample_size}
            """
            result = await connector.execute_query(query)
            
            sample_values = [str(row[0]) for row in result.rows]
            pii_by_pattern = self._check_patterns(sample_values)
            
            # Combine results
            if pii_by_name or pii_by_pattern:
                confidence = 0.9 if pii_by_name and pii_by_pattern else 0.7 if pii_by_name else 0.5
                pii_type = pii_by_name or pii_by_pattern
                
                results.append(PIIDetectionResult(
                    column_name=column['column_name'],
                    pii_type=pii_type,
                    confidence=confidence,
                    sample_values=sample_values[:5],  # First 5 samples
                    recommendation=self._get_recommendation(pii_type)
                ))
        
        return results
    
    def _check_column_name(self, column_name: str) -> Optional[PIIType]:
        """Check if column name indicates PII"""
        for pii_type, indicators in self.column_name_indicators.items():
            if any(indicator in column_name for indicator in indicators):
                return pii_type
        return None
    
    def _check_patterns(self, values: List[str]) -> Optional[PIIType]:
        """Check if values match PII patterns"""
        for pii_type, pattern in self.patterns.items():
            matches = sum(1 for v in values if pattern.match(v))
            if matches / len(values) > 0.8:  # 80% match threshold
                return pii_type
        return None
    
    def _get_recommendation(self, pii_type: PIIType) -> str:
        """Get security recommendation for PII type"""
        recommendations = {
            PIIType.SSN: "Encrypt column, restrict access, mask in reports",
            PIIType.EMAIL: "Consider hashing for analytics, mask partially in reports",
            PIIType.PHONE: "Mask last 4 digits in reports",
            PIIType.CREDIT_CARD: "Encrypt, mask all but last 4 digits, PCI-DSS compliance required",
            PIIType.ADDRESS: "Consider tokenization, mask in non-prod environments",
            PIIType.NAME: "Consider pseudonymization for analytics",
            PIIType.DATE_OF_BIRTH: "Calculate age instead of storing raw DOB where possible",
            PIIType.MEDICAL_RECORD: "HIPAA compliance required, encrypt, restrict access"
        }
        return recommendations.get(pii_type, "Review and classify data sensitivity")
```

### 8.5.2 Data Masking

```python
class DataMasker:
    """Mask sensitive data for display"""
    
    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email: j***@e******.com"""
        if '@' not in email:
            return email
        
        local, domain = email.split('@')
        masked_local = local[0] + '***' if len(local) > 1 else '***'
        masked_domain = domain[0] + '***' + domain.split('.')[-1] if '.' in domain else '***'
        return f"{masked_local}@{masked_domain}"
    
    @staticmethod
    def mask_ssn(ssn: str) -> str:
        """Mask SSN: ***-**-1234"""
        return f"***-**-{ssn[-4:]}" if len(ssn) >= 4 else "***"
    
    @staticmethod
    def mask_credit_card(cc: str) -> str:
        """Mask credit card: ****-****-****-1234"""
        digits = ''.join(c for c in cc if c.isdigit())
        return f"****-****-****-{digits[-4:]}" if len(digits) >= 4 else "****"
    
    @staticmethod
    def mask_phone(phone: str) -> str:
        """Mask phone: (***) ***-1234"""
        digits = ''.join(c for c in phone if c.isdigit())
        return f"(***) ***-{digits[-4:]}" if len(digits) >= 4 else "***"
    
    def mask_dataframe(self, df, pii_columns: Dict[str, PIIType]) -> pd.DataFrame:
        """
        Mask PII columns in dataframe
        
        Args:
            df: DataFrame to mask
            pii_columns: {column_name: PIIType}
        """
        masked_df = df.copy()
        
        for col_name, pii_type in pii_columns.items():
            if col_name not in masked_df.columns:
                continue
            
            if pii_type == PIIType.EMAIL:
                masked_df[col_name] = masked_df[col_name].apply(self.mask_email)
            elif pii_type == PIIType.SSN:
                masked_df[col_name] = masked_df[col_name].apply(self.mask_ssn)
            elif pii_type == PIIType.CREDIT_CARD:
                masked_df[col_name] = masked_df[col_name].apply(self.mask_credit_card)
            elif pii_type == PIIType.PHONE:
                masked_df[col_name] = masked_df[col_name].apply(self.mask_phone)
        
        return masked_df
```

## 8.6 Audit Logging

```python
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, Dict, Any
import json

@dataclass
class AuditLog:
    timestamp: datetime
    user_id: str
    action: str
    resource_type: str
    resource_id: str
    ip_address: str
    user_agent: str
    status: str  # SUCCESS, FAILURE, ERROR
    details: Dict[str, Any]
    session_id: Optional[str] = None

class AuditLogger:
    """Immutable audit logging"""
    
    def __init__(self, log_path: str = "./audit_logs"):
        self.log_path = log_path
        os.makedirs(log_path, exist_ok=True)
    
    def log(self, audit_log: AuditLog):
        """Write audit log (append-only)"""
        log_file = os.path.join(
            self.log_path,
            f"audit_{datetime.utcnow().strftime('%Y%m%d')}.jsonl"
        )
        
        with open(log_file, 'a') as f:
            f.write(json.dumps(asdict(audit_log), default=str) + '\n')
    
    def log_database_access(self, user_id: str, database: str, action: str, 
                           status: str, ip_address: str):
        """Log database access"""
        audit_log = AuditLog(
            timestamp=datetime.utcnow(),
            user_id=user_id,
            action=action,
            resource_type="database",
            resource_id=database,
            ip_address=ip_address,
            user_agent="",
            status=status,
            details={"database": database, "action": action}
        )
        self.log(audit_log)
    
    def log_validation_execution(self, user_id: str, validation_id: str, 
                                status: str, ip_address: str):
        """Log validation execution"""
        audit_log = AuditLog(
            timestamp=datetime.utcnow(),
            user_id=user_id,
            action="execute_validation",
            resource_type="validation",
            resource_id=validation_id,
            ip_address=ip_address,
            user_agent="",
            status=status,
            details={"validation_id": validation_id}
        )
        self.log(audit_log)
    
    def search_logs(self, user_id: Optional[str] = None, 
                   action: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None) -> List[AuditLog]:
        """Search audit logs"""
        # Implementation would parse JSONL files and filter
        pass
```

---

<a name="section-9-database-connection-visualization"></a>
# SECTION 9 – DATABASE CONNECTION VISUALIZATION

## 9.1 Connection Dashboard Architecture

### 9.1.1 Dashboard Components

```typescript
// frontend/src/pages/DatabaseDashboard.tsx

interface DatabaseConnection {
  id: string;
  name: string;
  type: 'oracle' | 'postgresql' | 'mysql' | 'sqlite';
  host: string;
  port: number;
  database: string;
  status: 'connected' | 'disconnected' | 'error';
  ssl_enabled: boolean;
  ssl_status: 'valid' | 'expired' | 'invalid';
  certificate_expiry: string;
  last_connected: string;
  connection_pool: {
    active: number;
    idle: number;
    max: number;
  };
  health: {
    response_time_ms: number;
    last_check: string;
    uptime_percentage: number;
  };
  metadata: {
    schemas: number;
    tables: number;
    total_rows: number;
    total_size_mb: number;
  };
}

export const DatabaseDashboard: React.FC = () => {
  const [connections, setConnections] = useState<DatabaseConnection[]>([]);
  const [selectedConnection, setSelectedConnection] = useState<string | null>(null);
  
  return (
    <Box>
      <Typography variant="h4">Database Connections</Typography>
      
      {/* Connection Grid */}
      <Grid container spacing={3}>
        {connections.map(conn => (
          <Grid item xs={12} md={6} lg={4} key={conn.id}>
            <ConnectionCard connection={conn} />
          </Grid>
        ))}
      </Grid>
      
      {/* Connection Health Matrix */}
      <ConnectionHealthMatrix connections={connections} />
      
      {/* Security Status */}
      <SecurityStatusPanel connections={connections} />
      
      {/* Data Flow Visualization */}
      <DataFlowDiagram connections={connections} />
    </Box>
  );
};
```

### 9.1.2 Connection Card Component

```typescript
// frontend/src/components/database/ConnectionCard.tsx

interface ConnectionCardProps {
  connection: DatabaseConnection;
}

export const ConnectionCard: React.FC<ConnectionCardProps> = ({ connection }) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected': return 'success';
      case 'disconnected': return 'default';
      case 'error': return 'error';
    }
  };
  
  const getDBIcon = (type: string) => {
    // Return appropriate icon for database type
    const icons = {
      oracle: <DatabaseIcon />,
      postgresql: <PostgresIcon />,
      mysql: <MySQLIcon />,
      sqlite: <SQLiteIcon />
    };
    return icons[type] || <DatabaseIcon />;
  };
  
  return (
    <Card>
      <CardHeader
        avatar={getDBIcon(connection.type)}
        title={connection.name}
        subheader={`${connection.type.toUpperCase()} • ${connection.host}:${connection.port}`}
        action={
          <Chip 
            label={connection.status} 
            color={getStatusColor(connection.status)}
            size="small"
          />
        }
      />
      
      <CardContent>
        {/* Connection Details */}
        <Box>
          <Typography variant="body2" color="textSecondary">
            Database: {connection.database}
          </Typography>
          
          <Box display="flex" alignItems="center" mt={1}>
            {connection.ssl_enabled ? (
              <>
                <LockIcon fontSize="small" color="primary" />
                <Typography variant="body2" ml={0.5}>
                  SSL Enabled ({connection.ssl_status})
                </Typography>
              </>
            ) : (
              <>
                <LockOpenIcon fontSize="small" color="warning" />
                <Typography variant="body2" ml={0.5}>
                  SSL Disabled
                </Typography>
              </>
            )}
          </Box>
        </Box>
        
        {/* Connection Pool Status */}
        <Box mt={2}>
          <Typography variant="caption" display="block">
            Connection Pool
          </Typography>
          <LinearProgress 
            variant="determinate" 
            value={(connection.connection_pool.active / connection.connection_pool.max) * 100}
            sx={{ mt: 1 }}
          />
          <Typography variant="caption">
            {connection.connection_pool.active}/{connection.connection_pool.max} active
          </Typography>
        </Box>
        
        {/* Health Metrics */}
        <Box mt={2}>
          <Grid container spacing={1}>
            <Grid item xs={6}>
              <Typography variant="caption" display="block">
                Response Time
              </Typography>
              <Typography variant="body2">
                {connection.health.response_time_ms}ms
              </Typography>
            </Grid>
            <Grid item xs={6}>
              <Typography variant="caption" display="block">
                Uptime
              </Typography>
              <Typography variant="body2">
                {connection.health.uptime_percentage}%
              </Typography>
            </Grid>
          </Grid>
        </Box>
        
        {/* Metadata Summary */}
        <Box mt={2}>
          <Divider />
          <Grid container spacing={1} mt={1}>
            <Grid item xs={4}>
              <Typography variant="caption" display="block">Schemas</Typography>
              <Typography variant="h6">{connection.metadata.schemas}</Typography>
            </Grid>
            <Grid item xs={4}>
              <Typography variant="caption" display="block">Tables</Typography>
              <Typography variant="h6">{connection.metadata.tables}</Typography>
            </Grid>
            <Grid item xs={4}>
              <Typography variant="caption" display="block">Size</Typography>
              <Typography variant="h6">{connection.metadata.total_size_mb} MB</Typography>
            </Grid>
          </Grid>
        </Box>
      </CardContent>
      
      <CardActions>
        <Button size="small" color="primary">
          Test Connection
        </Button>
        <Button size="small" color="primary">
          View Details
        </Button>
      </CardActions>
    </Card>
  );
};
```

This is Part 4. Should I continue with Part 5 (Sections 10-12: Result Management, Reporting, and AI Capabilities)?