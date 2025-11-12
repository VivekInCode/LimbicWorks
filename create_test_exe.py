"""
Test file generator for the Limbic Project
Creates multiple test .exe files with embedded tokens for testing the upload service
"""

import random
import string

def generate_token(length=32, hex_only=False):
    """Generate a random token (hex or alphanumeric)"""
    if hex_only:
        return ''.join(random.choices('0123456789ABCDEF', k=length))
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def create_test_exe(filename, file_type="standard"):
    """Create a test .exe file with embedded tokens
    
    Args:
        filename: Name of the file to create
        file_type: Type of test file - "standard", "api_keys", "bearer_tokens", "hex_only"
    """
    
    if file_type == "standard":
        # Standard mix of tokens
        tokens = [
            generate_token(32),  # Standard API key
            generate_token(40),  # Longer token
            f"Bearer {generate_token(40)}",  # Bearer token
            f"api_key: {generate_token(32)}",  # API key format
            f'token="{generate_token(40)}"',  # Token format
            generate_token(64, hex_only=True),  # Hex string
        ]
        content_description = "Standard token mix"
    elif file_type == "api_keys":
        # Focus on API keys
        tokens = [
            f"API_KEY={generate_token(40)}",
            f"SECRET_KEY={generate_token(32)}",
            f"api_key: {generate_token(36)}",
            f"access_key={generate_token(44)}",
            f"private_key={generate_token(48)}",
            generate_token(52),
        ]
        content_description = "API keys focused"
    elif file_type == "bearer_tokens":
        # Focus on Bearer tokens
        tokens = [
            f"Bearer {generate_token(40)}",
            f"Bearer {generate_token(64)}",
            f"Authorization: Bearer {generate_token(48)}",
            f"token: Bearer {generate_token(56)}",
            f"access_token: Bearer {generate_token(44)}",
            generate_token(60),
        ]
        content_description = "Bearer tokens focused"
    elif file_type == "hex_only":
        # Only hex tokens
        tokens = [
            generate_token(40, hex_only=True),
            generate_token(64, hex_only=True),
            generate_token(80, hex_only=True),
            generate_token(128, hex_only=True),
            generate_token(96, hex_only=True),
            generate_token(56, hex_only=True),
        ]
        content_description = "Hex tokens only"
    else:
        tokens = [generate_token(32)]
        content_description = "Default"
    
    # Create file content with tokens embedded
    content = f"""
Test Executable File: {filename}
Type: {content_description}
Generated for Limbic Project Testing

Embedded tokens and keys:
- Token 1: {tokens[0]}
- Token 2: {tokens[1]}
- Token 3: {tokens[2]}
- Token 4: {tokens[3]}
- Token 5: {tokens[4]}
- Token 6: {tokens[5]}

Additional metadata:
- File Type: {file_type}
- Generation Time: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Random Data: {generate_token(24)}

Configuration data:
- Setting 1: {generate_token(28)}
- Setting 2: {generate_token(32)}
- Setting 3: {generate_token(36)}

Binary section (simulated):
Some binary data: \\x00\\x01\\x02\\x03
Encryption key: {generate_token(44, hex_only=True)}
Hash value: {generate_token(64, hex_only=True)}

End of file content.
"""
    
    # Write to file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return len(tokens), content_description

def create_all_test_files():
    """Create all test .exe files"""
    test_files = [
        ("test_file.exe", "standard"),
        ("test_file_2.exe", "api_keys"),
        ("test_file_3.exe", "bearer_tokens"),
        ("test_file_4.exe", "hex_only"),
    ]
    
    print("Creating test files for Limbic Project...")
    print("=" * 60)
    
    total_tokens = 0
    for filename, file_type in test_files:
        token_count, description = create_test_exe(filename, file_type)
        total_tokens += token_count
        
        # Get file size
        import os
        file_size = os.path.getsize(filename)
        
        print(f"Created: {filename}")
        print(f"  Type: {description}")
        print(f"  Tokens: {token_count}")
        print(f"  Size: {file_size} bytes")
        print()
    
    print("=" * 60)
    print(f"Total test files created: {len(test_files)}")
    print(f"Total tokens embedded: {total_tokens}")
    print("\nAll test files are ready for upload testing!")

if __name__ == "__main__":
    create_all_test_files()
