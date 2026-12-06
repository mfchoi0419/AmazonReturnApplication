#!/bin/bash

set -e
cd "$(dirname "$0")"

mongorestore \
  --uri="mongodb://localhost:27017/" \
  --archive=AmazonReturnService.archive.gz \
  --gzip \
  --stopOnError

echo "MongoDB restoration completed."