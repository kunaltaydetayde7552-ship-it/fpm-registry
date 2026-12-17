def check_registry_entry(name,version,entry,dump=True):
    """Checks registry toml entry"""

    if not isinstance(entry, dict):
        raise Exception(f"registry.toml: unexpected format for package "
                        + f"'{name}-{version}', entry:\n {entry}")

    if dump:
        print(f"Package: {name}    Version: {version}")

    # Required keys
    for key in ["git"]:
        if key not in entry:
            raise Exception(f"registry.toml: missing required key "
                          + f"'{key}' for package '{name}-{version}'")
    
    # Exactly one explicit reference (tag or branch) is required for versioned entries.
    reference_keys = ["tag", "branch"]
    reference_count = sum(k in entry for k in reference_keys)
    if version != "latest" and reference_count != 1:
        raise Exception(f"registry.toml: versioned package '{name}-{version}'"
                         + f" must specify exactly one git reference (tag/branch)")
    if version == "latest" and reference_count > 1:
        raise Exception(f"registry.toml: package '{name}-{version}'"
                         + f" must not specify both tag and branch")

    if dump:
        print("        git:", entry["git"])
        if "tag" in entry:
            print("        tag:", entry["tag"])
        if "branch" in entry:
            print("        branch:", entry["branch"])
    

def check_fpm_toml(contents):
    """Checks contents of fpm.toml, returns cut-down version for json index"""
    import toml

    p = toml.loads(contents)

    fpm_info = {}
    
    # Must be present, copied to json
    required_keys = ["name", "version", "license", "author", 
                       "maintainer", "copyright"]

    # Optionally present, copied to json
    optional_keys = ["description", "executable", "dependencies",
                     "dev-dependencies"]

    # Optionally present, not copied to json
    other_keys = ["test", "library", "build", "extra"]

    # Check for required keys
    for key in required_keys:
        if key not in p:
            raise Exception(f"Missing required key '{key}' in fpm.toml.")

    for key in p.keys():
        if key not in required_keys + optional_keys + other_keys:
            print(f"        (!) Warning: unexpected key '{key}; in fpm.toml")

    # Copy keys to dict for json index
    for key in required_keys:
        fpm_info[key] = p[key]

    for key in optional_keys:
        if key in p:
            fpm_info[key] = p[key]
        else:
            fpm_info[key] = None
    
    return fpm_info
