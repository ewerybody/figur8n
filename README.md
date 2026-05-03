# figur8n

A data driven configuration subsystem.

## why?

* **I'd want nice dev experience**.
  * It should be usable like `config_object.setting_property` to get a setting
    and `config_object.setting_property = value` to set it.
  * The properties are nicely autocompleted and documented
    although the data comes from and goes to JSON (or other later on)
  * Source of truth is data not code: Set things in default-JSON-Schema
    and have the config class auto-updated.
  * There is (optional) runtime validation.
