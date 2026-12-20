#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
dotnet run --project tests/BitPal.Sdk.Tests.csproj -c Release
dotnet pack src/BitPal.Sdk.csproj -c Release -o artifacts
package="$PWD/artifacts/BitPal.Sdk.1.0.0.nupkg"
test -f "$package"
python3 - "$package" <<'PY'
import sys,zipfile,xml.etree.ElementTree as ET
with zipfile.ZipFile(sys.argv[1]) as z:
    names=set(z.namelist()); assert 'README.md' in names and 'LICENSE' in names and 'lib/net8.0/BitPal.Sdk.dll' in names
    tree=ET.fromstring(z.read('BitPal.Sdk.nuspec'))
    m=tree.find('{*}metadata'); assert m.find('{*}id').text=='BitPal.Sdk' and m.find('{*}version').text=='1.0.0' and m.find('{*}license').text=='MIT'
    assert all(not x.endswith(('Program.cs','Integration.cs')) for x in names)
    print('Package metadata and content verified.')
PY
# Restore the ASP.NET sample from the packed NuGet feed, not the source project.
cache=$(mktemp -d)
trap 'rm -rf "$cache"' EXIT
NUGET_PACKAGES="$cache" dotnet restore examples/aspnetcore/BitPal.AspNetCore.Example.csproj -p:UsePackagedSdk=true --source "$PWD/artifacts"
NUGET_PACKAGES="$cache" dotnet build examples/aspnetcore/BitPal.AspNetCore.Example.csproj -c Release --no-restore -p:UsePackagedSdk=true
