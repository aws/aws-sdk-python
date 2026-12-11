# aws-sdk-lambda-function-builder

This package removes components from installed `aws_sdk_*` packages that are
not needed at runtime, to reduce the size of an AWS Lambda deployment package.

## Usage

```python
from aws_sdk_lambda_function_builder import pare

result = pare("build/")
print(result.bytes_saved)
```

`pare` operates on the `aws_sdk_*` packages directly under the given
directory, such as a `pip install --target` directory. It deletes certain `*.pyi`
files unused by the runtime, and removes comments and docstrings from `.py`
files. Other packages are not modified.
