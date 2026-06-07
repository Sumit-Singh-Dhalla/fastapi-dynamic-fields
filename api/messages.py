"""
messages file
"""
SUCCESS_MESSAGE = {
    "field-created": "Field created successfully.",
    "fields-fetched": "Fields fetched successfully.",
    "field-fetched": "Field fetched successfully.",
    "field-updated": "Field updated successfully.",
    "field-deleted": "Field deleted successfully.",
    "tree-fetched": "Field tree fetched successfully.",
}

ERROR_MESSAGE = {
    "field-not-found": "Field not found.",
    "field-name-exists": "A field with this name already exists under the same parent.",
    "field-self-parent": "A field cannot be its own parent.",
    "field-circular-ref": "Setting this parent would create a circular reference.",
    "invalid-field-type": "Invalid field type.",
}
