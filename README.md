# figur8n

A schema based application configuration subsystem.

## why?

* I'd want nice **dev experience**! (1st, yeah well sorry :D)
  * It's usable like:\
    `config_object.setting_property` to get a setting and\
    `config_object.setting_property = value` to set it. Voilà!
  * Properties are nicely **autocompleted** and **documented**\
    although data comes from and goes to JSON (or other)
  * Source of truth is **data** not code!\
    Set things in default JSON-Schema\
    have config class auto-updated
  * There is (optional) runtime validation.

* Let's have nice **user experience** as well!
  * config UIs are build on solid data foundation
  * documentation already built-in
  * types and limits built-in
  * i18n easily build on top

There are many half-okayish solutions already and I've written and contributed to quite a couple as well! [I know...](https://xkcd.com/927/)\
But we've come a long way and so far there is nothing I came across that covers most (of my) use cases and has a rock solid foundation like [JSON Schema](https://json-schema.org/).

