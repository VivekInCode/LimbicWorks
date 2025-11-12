# Test File Guide for Limbic Project

## .exe File Structure for Testing

The token extraction service can work with different types of files:

### Option 1: Text-based Test Files (Recommended for Testing)

For testing purposes, you can create a text file with embedded tokens and rename it to `.exe`. The service will extract tokens from the text content.

**Using the test file generator:**

```bash
python create_test_exe.py
```

This creates `test_file.exe` with various token patterns embedded.

**Manual creation:**

Create a text file with content like:

```
api_key: abc123def456ghi789jkl012mno345pqr678
Bearer token123456789012345678901234567890
token="ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890"
```

Then rename it to `test.exe`.

### Option 2: Real .exe Files

Real Windows executable files are binary files with a specific structure:

#### PE (Portable Executable) Format Structure:
1. **DOS Header** (64 bytes) - Contains "MZ" signature
2. **PE Header** - Contains "PE" signature and file metadata
3. **Section Headers** - Describes code, data, resources sections
4. **Sections** - Actual executable code and data:
   - `.text` - Executable code
   - `.data` - Initialized data
   - `.rdata` - Read-only data (strings, constants)
   - `.rsrc` - Resources (icons, strings, version info)

#### Token Extraction from Real .exe Files:

The current implementation searches for tokens in two ways:

1. **UTF-8 Text Extraction**: Decodes the file as UTF-8 and searches for text patterns. This works for:
   - String literals in the `.rdata` section
   - Hardcoded tokens in the code/data sections
   - Resources section strings

2. **Binary Pattern Search**: Searches for alphanumeric sequences directly in binary data, which can find:
   - Tokens embedded in binary format
   - Hex-encoded tokens
   - ASCII sequences within binary data

### Token Patterns Detected

The service searches for:

1. **Long alphanumeric strings** (32+ characters): `abc123def456...`
2. **Hex strings** (40+ characters): `0123456789ABCDEF...`
3. **Bearer tokens**: `Bearer abc123...`
4. **API keys**: `api_key: abc123...` or `api-key=abc123...`
5. **Token patterns**: `token="abc123..."` or `token: abc123...`

### Limitations

- **Binary .exe files**: While the service can extract tokens from binary files, it works best with:
  - Text-based test files
  - .exe files with embedded string literals
  - Resources section containing tokens
  
- **Encrypted/Packed executables**: Tokens in encrypted or packed executables may not be found unless decrypted/unpacked first.

- **Token length**: Only tokens with 20+ characters are extracted to reduce false positives.

### Testing Recommendations

1. **Quick Testing**: Use the `create_test_exe.py` script to generate test files
2. **Real-world Testing**: Use actual .exe files that you know contain tokens
3. **Custom Test Files**: Create text files with your own token patterns and rename to `.exe`

### Example Test File Content

```text
Application Configuration File
API_KEY=sk_live_1234567890abcdefghijklmnopqrstuvwxyz
SECRET_TOKEN=Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9
DATABASE_PASSWORD=mySecurePassword1234567890
ACCESS_TOKEN=abcdef123456789012345678901234567890
```

Save as `test.exe` and upload to test the service.

