# gpt-oss:20b-8k: language test prompts and responses
Run 2026-12-05. Prompts are rebuilt from `langtest.py` and `snippets.py`, which produced them. Write tasks show the full reply. Predict tasks show only the answer taken from the reply's code block (the rest of the reply and the model's hidden reasoning weren't saved).

## Write: Python

### Prompt (same for all 3 attempts)

````text
Write def parse_duration(s: str) -> int in Python.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (12.7 s)

````text
```python
import re

def parse_duration(s: str) -> int:
    """
    Parse a duration string consisting of optional hour (h), minute (m), and second (s) parts.
    Each part is one or more digits followed by the unit character.
    Units must appear at most once and in the order h → m → s.
    Returns the total number of seconds, or -1 if the string is invalid.
    """
    pattern = re.compile(r'^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$')
    match = pattern.fullmatch(s)
    if not match:
        return -1

    hours, minutes, seconds = match.groups()

    # At least one part must be present
    if hours is None and minutes is None and seconds is None:
        return -1

    total = 0
    if hours is not None:
        total += int(hours) * 3600
    if minutes is not None:
        total += int(minutes) * 60
    if seconds is not None:
        total += int(seconds)

    return total
```
````

### Attempt 2: 16/16 (17.6 s)

````text
```python
import re

def parse_duration(s: str) -> int:
    """Convert a duration string into seconds.

    The string must consist of one or more parts, each part being one or more
    ASCII digits followed by a unit: 'h', 'm', or 's'.  Units can appear at
    most once, in the order h → m → s, and at least one part must be present.
    Any deviation results in -1.

    Examples:
        "1h30m15s" -> 5415
        "45s"      -> 45
        "1h5s"     -> 3605
    """
    if not s:
        return -1

    pattern = re.compile(r'^(?:(?P<h>[0-9]+)h)?(?:(?P<m>[0-9]+)m)?(?:(?P<s>[0-9]+)s)?$')
    match = pattern.fullmatch(s)
    if not match:
        return -1

    h = int(match.group('h')) if match.group('h') else 0
    m_val = int(match.group('m')) if match.group('m') else 0
    s_val = int(match.group('s')) if match.group('s') else 0

    return h * 3600 + m_val * 60 + s_val
```
````

### Attempt 3: 16/16 (9.9 s)

````text
```python
import re

def parse_duration(s: str) -> int:
    pattern = re.compile(r'^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$')
    match = pattern.fullmatch(s)
    if not match:
        return -1
    h, m, sec = match.groups()
    if h is None and m is None and sec is None:
        return -1
    total = 0
    if h is not None:
        total += int(h) * 3600
    if m is not None:
        total += int(m) * 60
    if sec is not None:
        total += int(sec)
    return total
```
````

## Write: JavaScript

### Prompt (same for all 3 attempts)

````text
Write function parseDuration(s) in JavaScript.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (9.4 s)

````text
```javascript
function parseDuration(s) {
    const regex = /^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/;
    const match = regex.exec(s);
    if (!match) return -1;
    // Ensure at least one part is present
    if (!match[1] && !match[2] && !match[3]) return -1;

    let seconds = 0;
    if (match[1]) seconds += parseInt(match[1], 10) * 3600;
    if (match[2]) seconds += parseInt(match[2], 10) * 60;
    if (match[3]) seconds += parseInt(match[3], 10);

    return seconds;
}
```
````

### Attempt 2: 16/16 (12.6 s)

````text
```javascript
function parseDuration(s) {
    if (!s || s.length === 0) return -1;
    let i = 0, total = 0, lastUnitIndex = -1;
    const n = s.length;
    while (i < n) {
        const start = i;
        while (i < n && s[i] >= '0' && s[i] <= '9') i++;
        if (i === start) return -1; // missing digits
        const num = Number(s.slice(start, i));
        if (i >= n) return -1; // missing unit
        const unit = s[i++];
        let unitIndex, mul;
        if (unit === 'h') { unitIndex = 0; mul = 3600; }
        else if (unit === 'm') { unitIndex = 1; mul = 60; }
        else if (unit === 's') { unitIndex = 2; mul = 1; }
        else return -1; // unknown unit
        if (unitIndex <= lastUnitIndex) return -1; // repeated or wrong order
        lastUnitIndex = unitIndex;
        total += num * mul;
    }
    return total;
}
```
````

### Attempt 3: 16/16 (9.7 s)

````text
```javascript
function parseDuration(s) {
  if (typeof s !== 'string' || s.length === 0) return -1;
  const regex = /^(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?$/;
  const match = regex.exec(s);
  if (!match) return -1;
  // At least one part must be present
  if (!match[1] && !match[2] && !match[3]) return -1;
  const hours = parseInt(match[1] || '0', 10);
  const minutes = parseInt(match[2] || '0', 10);
  const seconds = parseInt(match[3] || '0', 10);
  return hours * 3600 + minutes * 60 + seconds;
}
```
````

## Write: TypeScript

### Prompt (same for all 3 attempts)

````text
Write function parseDuration(s: string): number in TypeScript.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (9.3 s)

````text
```typescript
function parseDuration(s: string): number {
    if (s.length === 0) return -1;

    const pattern = /^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/;
    const match = pattern.exec(s);
    if (!match) return -1;

    const hours = match[1] ? parseInt(match[1], 10) : 0;
    const minutes = match[2] ? parseInt(match[2], 10) : 0;
    const seconds = match[3] ? parseInt(match[3], 10) : 0;

    return hours * 3600 + minutes * 60 + seconds;
}
```
````

### Attempt 2: 16/16 (7.3 s)

````text
```ts
function parseDuration(s: string): number {
    if (s.length === 0) return -1;

    const re = /^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/;
    const m = re.exec(s);
    if (!m) return -1;

    const [ , hStr, mStr, sStr ] = m;
    if (!hStr && !mStr && !sStr) return -1; // no part matched

    const h = hStr ? parseInt(hStr, 10) : 0;
    const mi = mStr ? parseInt(mStr, 10) : 0;
    const sec = sStr ? parseInt(sStr, 10) : 0;

    return h * 3600 + mi * 60 + sec;
}
```
````

### Attempt 3: 16/16 (12.1 s)

````text
```ts
function parseDuration(s: string): number {
  const re = /^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/;
  const m = re.exec(s);
  if (!m) return -1;

  const hStr = m[1];
  const mStr = m[2];
  const sStr = m[3];

  if (hStr === undefined && mStr === undefined && sStr === undefined) return -1;

  const h = hStr ? parseInt(hStr, 10) : 0;
  const min = mStr ? parseInt(mStr, 10) : 0;
  const sec = sStr ? parseInt(sStr, 10) : 0;

  return h * 3600 + min * 60 + sec;
}
```
````

## Write: Bash

### Prompt (same for all 3 attempts)

````text
Write a Bash function parse_duration that takes the string as $1 and prints the result to stdout in Bash.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (13.6 s)

````text
```bash
parse_duration() {
    local str="$1"

    # Empty string is invalid
    if [[ -z "$str" ]]; then
        printf '%s\n' "-1"
        return
    fi

    # Regex: optional groups for h, m, s in order
    local regex='^([0-9]+h)?([0-9]+m)?([0-9]+s)?$'
    if [[ $str =~ $regex ]]; then
        local h=${BASH_REMATCH[1]}
        local m=${BASH_REMATCH[2]}
        local s=${BASH_REMATCH[3]}

        local hours=0 minutes=0 seconds=0

        if [[ -n "$h" ]]; then
            hours=${h%h}
        fi
        if [[ -n "$m" ]]; then
            minutes=${m%m}
        fi
        if [[ -n "$s" ]]; then
            seconds=${s%s}
        fi

        local total=$((hours * 3600 + minutes * 60 + seconds))
        printf '%s\n' "$total"
    else
        printf '%s\n' "-1"
    fi
}
```
````

### Attempt 2: 16/16 (25.7 s)

````text
```bash
parse_duration() {
    local input="$1"
    [[ -z "$input" ]] && { echo -1; return; }
    if [[ $input =~ ^([0-9]+h)?([0-9]+m)?([0-9]+s)?$ ]]; then
        # Ensure at least one part is present
        if [[ -z ${BASH_REMATCH[1]} && -z ${BASH_REMATCH[2]} && -z ${BASH_REMATCH[3]} ]]; then
            echo -1
            return
        fi
        local total=0
        if [[ -n ${BASH_REMATCH[1]} ]]; then
            local h=${BASH_REMATCH[1]%h}
            total=$(( total + h * 3600 ))
        fi
        if [[ -n ${BASH_REMATCH[2]} ]]; then
            local m=${BASH_REMATCH[2]%m}
            total=$(( total + m * 60 ))
        fi
        if [[ -n ${BASH_REMATCH[3]} ]]; then
            local s_sec=${BASH_REMATCH[3]%s}
            total=$(( total + s_sec ))
        fi
        echo "$total"
    else
        echo -1
    fi
}
```
````

### Attempt 3: 16/16 (11.6 s)

````text
```bash
parse_duration() {
    local input="$1"

    # Empty input is invalid
    [[ -z "$input" ]] && { echo -1; return; }

    # Validate format: optional h, then optional m, then optional s
    # Each unit may appear at most once and must follow the order h -> m -> s
    if ! [[ $input =~ ^([0-9]+h)?([0-9]+m)?([0-9]+s)?$ ]]; then
        echo -1
        return
    fi

    # Extract numeric parts (remove the trailing unit letter)
    local h="${BASH_REMATCH[1]%%h}"
    local m="${BASH_REMATCH[2]%%m}"
    local s="${BASH_REMATCH[3]%%s}"

    # At least one part must be present
    [[ -z "$h" && -z "$m" && -z "$s" ]] && { echo -1; return; }

    # Compute total seconds
    local total=0
    (( total += (${h:-0}) * 3600 ))
    (( total += (${m:-0}) * 60 ))
    (( total += (${s:-0}) ))

    echo "$total"
}
```
````

## Write: C

### Prompt (same for all 3 attempts)

````text
Write int parse_duration(const char *s) in C.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (54.8 s)

````text
```c
#include <ctype.h>
#include <limits.h>

int parse_duration(const char *s) {
    if (!s || *s == '\0')
        return -1;

    unsigned long long total = 0;
    int seen_h = 0, seen_m = 0, seen_s = 0;
    const char *p = s;

    while (*p) {
        if (!isdigit((unsigned char)*p))
            return -1;

        unsigned long long value = 0;
        while (*p && isdigit((unsigned char)*p)) {
            value = value * 10 + (*p - '0');
            p++;
        }

        if (*p == '\0')
            return -1; /* missing unit */

        char unit = *p++;
        unsigned long long part = 0;

        switch (unit) {
        case 'h':
            if (seen_h || seen_m || seen_s)
                return -1;
            if (value > ULLONG_MAX / 3600ULL)
                return -1;
            part = value * 3600ULL;
            seen_h = 1;
            break;
        case 'm':
            if (seen_m || seen_s)
                return -1;
            if (value > ULLONG_MAX / 60ULL)
                return -1;
            part = value * 60ULL;
            seen_m = 1;
            break;
        case 's':
            if (seen_s)
                return -1;
            part = value;
            seen_s = 1;
            break;
        default:
            return -1;
        }

        if (total + part > (unsigned long long)INT_MAX)
            return -1;
        total += part;
    }

    return (int)total;
}
```
````

### Attempt 2: 16/16 (19.0 s)

````text
```c
#include <ctype.h>

int parse_duration(const char *s)
{
    if (!s)
        return -1;

    int total = 0;
    int last_unit_index = -1; /* h = 0, m = 1, s = 2 */
    int i = 0;

    if (s[0] == '\0')
        return -1; /* empty string */

    while (s[i] != '\0') {
        /* Parse a non‑empty sequence of digits */
        int val = 0;
        int digit_count = 0;
        while (isdigit((unsigned char)s[i])) {
            digit_count++;
            val = val * 10 + (s[i] - '0');
            i++;
        }
        if (digit_count == 0)
            return -1; /* missing digits */

        /* A unit must follow the digits */
        if (s[i] == '\0')
            return -1; /* no unit after digits */

        char unit = s[i];
        i++; /* consume the unit */

        int unit_index;
        int multiplier;
        if (unit == 'h') {
            unit_index = 0;
            multiplier = 3600;
        } else if (unit == 'm') {
            unit_index = 1;
            multiplier = 60;
        } else if (unit == 's') {
            unit_index = 2;
            multiplier = 1;
        } else {
            return -1; /* unknown unit */
        }

        /* Units must appear in order and not repeat */
        if (unit_index <= last_unit_index)
            return -1;

        last_unit_index = unit_index;
        total += val * multiplier;
    }

    return total;
}
```
````

### Attempt 3: 16/16 (21.9 s)

````text
```c
#include <ctype.h>
#include <limits.h>

int parse_duration(const char *s)
{
    if (!s || *s == '\0')
        return -1;

    const char *p = s;
    long long total = 0;
    int last_order = -1;           /* -1 = none seen yet */

    while (*p != '\0')
    {
        /* parse number */
        if (!isdigit((unsigned char)*p))
            return -1;

        long long num = 0;
        while (isdigit((unsigned char)*p))
        {
            num = num * 10 + (*p - '0');
            p++;
        }

        /* a unit must follow the number */
        if (*p == '\0')
            return -1;

        char unit = *p;
        int order;
        switch (unit)
        {
            case 'h': order = 0; break;
            case 'm': order = 1; break;
            case 's': order = 2; break;
            default: return -1;   /* unknown unit */
        }

        /* enforce ordering and uniqueness */
        if (order <= last_order)
            return -1;
        last_order = order;

        /* accumulate seconds */
        switch (unit)
        {
            case 'h': total += num * 3600; break;
            case 'm': total += num * 60;   break;
            case 's': total += num;        break;
        }

        p++;   /* move past the unit */
    }

    /* at least one part must have been present */
    if (last_order == -1)
        return -1;

    if (total > INT_MAX)
        return -1;

    return (int)total;
}
```
````

## Write: C++

### Prompt (same for all 3 attempts)

````text
Write long parse_duration(const std::string& s) in C++.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (20.3 s)

````text
```cpp
#include <string>
#include <cctype>
#include <limits>

long parse_duration(const std::string& s)
{
    if (s.empty()) return -1;

    long long total = 0;
    size_t i = 0;
    const size_t n = s.size();
    int lastOrder = 0;          // 0 = none, 1 = h, 2 = m, 3 = s
    bool hasPart = false;

    while (i < n) {
        // Parse digits
        size_t start = i;
        while (i < n && std::isdigit(static_cast<unsigned char>(s[i]))) {
            ++i;
        }
        if (i == start) return -1; // missing digits

        long long value = 0;
        for (size_t j = start; j < i; ++j) {
            value = value * 10 + (s[j] - '0');
        }

        // Parse unit
        if (i >= n) return -1;          // missing unit
        char unit = s[i];
        int order = 0;
        long long mult = 0;
        if (unit == 'h') { order = 1; mult = 3600; }
        else if (unit == 'm') { order = 2; mult = 60; }
        else if (unit == 's') { order = 3; mult = 1; }
        else return -1;                 // unknown unit

        if (order == lastOrder) return -1;     // repeated unit
        if (order < lastOrder) return -1;      // wrong order

        // Accumulate
        if (value > std::numeric_limits<long long>::max() / mult)
            return -1;                         // overflow
        total += value * mult;
        if (total > std::numeric_limits<long long>::max())
            return -1;                         // overflow

        hasPart = true;
        lastOrder = order;
        ++i; // skip unit
    }

    if (!hasPart) return -1; // no parts found

    return static_cast<long>(total);
}
```
````

### Attempt 2: 16/16 (19.6 s)

````text
```cpp
#include <string>
#include <cctype>
#include <climits>
#include <stdexcept>

long parse_duration(const std::string& s) {
    if (s.empty())
        return -1;

    long long total = 0;
    size_t i = 0;
    int last_unit = -1;                 // 0 = h, 1 = m, 2 = s
    bool seen[3] = {false, false, false};

    while (i < s.size()) {
        if (!std::isdigit(static_cast<unsigned char>(s[i])))
            return -1;                   // no digits where expected

        size_t start = i;
        while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i])))
            ++i;

        long long value;
        try {
            value = std::stoll(s.substr(start, i - start));
        } catch (...) {
            return -1;                   // number too big or invalid
        }

        if (i >= s.size())
            return -1;                   // missing unit after number

        char unit = s[i++];
        int idx;
        long long mult;
        switch (unit) {
            case 'h': idx = 0; mult = 3600; break;
            case 'm': idx = 1; mult = 60;   break;
            case 's': idx = 2; mult = 1;    break;
            default: return -1;             // unknown unit
        }

        if (seen[idx])
            return -1;                     // unit repeated
        if (idx < last_unit)
            return -1;                     // wrong order

        seen[idx] = true;
        last_unit = idx;

        if (value > 0 && mult > LLONG_MAX / value)
            return -1;                     // multiplication would overflow
        total += value * mult;
        if (total < 0)                     // addition overflow
            return -1;
    }

    return static_cast<long>(total);
}
```
````

### Attempt 3: 16/16 (15.2 s)

````text
```cpp
#include <string>
#include <cctype>
#include <climits>
#include <limits>
#include <cstdlib>

long parse_duration(const std::string& s) {
    if (s.empty())
        return -1;

    long long total = 0;
    std::size_t i = 0;
    int lastUnitIdx = -1; // -1 before any unit

    while (i < s.size()) {
        // Parse digits
        std::size_t start = i;
        while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i])))
            ++i;

        if (start == i)          // no digits found
            return -1;

        // Convert digits to integer
        long long value;
        try {
            value = std::stoll(s.substr(start, i - start));
        } catch (...) {
            return -1;
        }

        if (i >= s.size())       // unit missing
            return -1;

        // Parse unit
        char unit = s[i++];
        int unitIdx;
        long long multiplier;
        switch (unit) {
            case 'h': unitIdx = 0; multiplier = 3600; break;
            case 'm': unitIdx = 1; multiplier = 60;   break;
            case 's': unitIdx = 2; multiplier = 1;    break;
            default:  return -1;
        }

        if (unitIdx <= lastUnitIdx)   // repeated or out of order unit
            return -1;
        lastUnitIdx = unitIdx;

        // Check for overflow in multiplication and addition
        if (value > LLONG_MAX / multiplier)
            return -1;
        long long add = value * multiplier;
        if (total > LLONG_MAX - add)
            return -1;

        total += add;
    }

    if (total > static_cast<long long>(std::numeric_limits<long>::max()))
        return -1;

    return static_cast<long>(total);
}
```
````

## Write: Rust

### Prompt (same for all 3 attempts)

````text
Write fn parse_duration(s: &str) -> i64 in Rust.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (13.4 s)

````text
```rust
fn parse_duration(s: &str) -> i64 {
    if s.is_empty() {
        return -1;
    }

    let mut total: i64 = 0;
    let mut digits = String::new();
    let mut last_unit_index: i32 = -1;

    for ch in s.chars() {
        if ch.is_ascii_digit() {
            digits.push(ch);
        } else if ch == 'h' || ch == 'm' || ch == 's' {
            if digits.is_empty() {
                return -1; // missing digits before unit
            }

            let num: i64 = match digits.parse() {
                Ok(v) => v,
                Err(_) => return -1, // number too large or invalid
            };
            digits.clear();

            let unit_index = match ch {
                'h' => 0,
                'm' => 1,
                's' => 2,
                _ => unreachable!(),
            };

            if unit_index <= last_unit_index {
                return -1; // repeated or out-of-order unit
            }
            last_unit_index = unit_index;

            let add_seconds = match ch {
                'h' => num.checked_mul(3600),
                'm' => num.checked_mul(60),
                's' => Some(num),
                _ => None, // unreachable
            };

            match add_seconds {
                Some(v) => {
                    if total.checked_add(v).is_none() {
                        return -1; // overflow
                    }
                    total += v;
                }
                None => return -1, // multiplication overflow
            }
        } else {
            return -1; // invalid character
        }
    }

    if !digits.is_empty() {
        return -1; // trailing digits without unit
    }

    if last_unit_index == -1 {
        return -1; // no unit found
    }

    total
}
```
````

### Attempt 2: 16/16 (18.2 s)

````text
```rust
pub fn parse_duration(s: &str) -> i64 {
    if s.is_empty() {
        return -1;
    }

    let bytes = s.as_bytes();
    let len = bytes.len();
    let mut i = 0usize;
    let mut seen = [false; 3];
    let mut last_unit = -1i32;
    let mut total: i128 = 0;
    let mut parts_found = false;

    while i < len {
        // Parse digits
        let start = i;
        while i < len && bytes[i].is_ascii_digit() {
            i += 1;
        }
        if start == i {
            return -1; // no digits before unit
        }

        // Convert number
        let num_str = &s[start..i];
        let val: i128 = match num_str.parse() {
            Ok(v) => v,
            Err(_) => return -1,
        };

        // Parse unit
        if i >= len {
            return -1; // missing unit
        }
        let unit_char = bytes[i] as char;
        i += 1;

        let unit_idx = match unit_char {
            'h' => 0,
            'm' => 1,
            's' => 2,
            _ => return -1, // unknown unit
        };

        // Check repeat and order
        if seen[unit_idx] {
            return -1; // unit repeated
        }
        if unit_idx as i32 <= last_unit {
            return -1; // wrong order
        }
        seen[unit_idx] = true;
        last_unit = unit_idx as i32;

        // Convert to seconds
        let add = match unit_idx {
            0 => match val.checked_mul(3600) {
                Some(v) => v,
                None => return -1,
            },
            1 => match val.checked_mul(60) {
                Some(v) => v,
                None => return -1,
            },
            2 => val,
            _ => 0, // unreachable
        };

        total = match total.checked_add(add) {
            Some(v) => v,
            None => return -1,
        };

        if total > i64::MAX as i128 {
            return -1; // overflow
        }

        parts_found = true;
    }

    if !parts_found {
        return -1;
    }

    total as i64
}
```
````

### Attempt 3: 16/16 (11.5 s)

````text
```rust
fn parse_duration(s: &str) -> i64 {
    if s.is_empty() {
        return -1;
    }

    let bytes = s.as_bytes();
    let mut i = 0usize;
    let mut total: i64 = 0;
    let mut last_unit_index = 0; // 0 = none, 1 = h, 2 = m, 3 = s
    let mut found_part = false;

    while i < bytes.len() {
        // Parse digits
        let start = i;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        if start == i {
            return -1; // No digits before unit
        }

        // Convert digits to i64
        let num = match std::str::from_utf8(&bytes[start..i]) {
            Ok(num_str) => match num_str.parse::<i64>() {
                Ok(n) => n,
                Err(_) => return -1,
            },
            Err(_) => return -1,
        };

        // Expect a unit
        if i >= bytes.len() {
            return -1; // No unit after digits
        }
        let unit_char = bytes[i] as char;
        let unit_index = match unit_char {
            'h' => 1,
            'm' => 2,
            's' => 3,
            _ => return -1,
        };

        // Enforce order and uniqueness
        if unit_index <= last_unit_index {
            return -1;
        }
        last_unit_index = unit_index;

        // Compute seconds for this part
        let multiplier = match unit_char {
            'h' => 3600,
            'm' => 60,
            's' => 1,
            _ => unreachable!(),
        };
        let part_seconds = match num.checked_mul(multiplier) {
            Some(v) => v,
            None => return -1,
        };

        // Accumulate total
        total = match total.checked_add(part_seconds) {
            Some(v) => v,
            None => return -1,
        };

        found_part = true;
        i += 1; // Skip the unit character
    }

    if !found_part {
        return -1;
    }

    total
}
```
````

## Write: Ruby

### Prompt (same for all 3 attempts)

````text
Write def parse_duration(s) in Ruby.

A duration string looks like "1h30m15s", "45s", "2h", "90m" or "1h5s": each part is one or more ASCII digits followed by a unit h, m or s. Each unit appears at most once, units appear in the order h, m, s, and at least one part is present. Return the total number of seconds. If the string is empty or breaks any rule (unknown unit, missing digits, wrong order, repeated unit, spaces, signs, a number with no unit), return -1.

Standard library only. Do not include a main function, tests, exports or example usage. Reply with only the code in one fenced code block.
````

### Attempt 1: 16/16 (7.9 s)

````text
```ruby
def parse_duration(s)
  return -1 if s.empty?
  m = s.match(/\A(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?\z/)
  return -1 unless m

  h = m[1] ? m[1].to_i : 0
  m_val = m[2] ? m[2].to_i : 0
  s_val = m[3] ? m[3].to_i : 0

  h * 3600 + m_val * 60 + s_val
end
```
````

### Attempt 2: 16/16 (11.1 s)

````text
```ruby
def parse_duration(s)
  return -1 if s.empty?
  m = s.match(/^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/)
  return -1 unless m
  hours = m[1] ? m[1].to_i : 0
  mins   = m[2] ? m[2].to_i : 0
  secs   = m[3] ? m[3].to_i : 0
  hours * 3600 + mins * 60 + secs
end
```
````

### Attempt 3: 16/16 (6.8 s)

````text
```ruby
def parse_duration(str)
  return -1 if str.empty?

  match = str.match(/\A(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?\z/)
  return -1 unless match

  hours   = match[1] ? match[1].to_i : 0
  minutes = match[2] ? match[2].to_i : 0
  seconds = match[3] ? match[3].to_i : 0

  hours * 3600 + minutes * 60 + seconds
end
```
````

## Write: SQL (SQLite)

### Prompt (same for all 3 attempts)

````text
SQLite table: orders(id INTEGER, customer TEXT, amount REAL, created_at TEXT) where created_at is 'YYYY-MM-DD'. Write one query returning customer, order_count, total_amount for orders created in 2025, only for customers whose 2025 total is greater than 100, sorted by total_amount descending then customer ascending. Reply with only the SQL in one fenced code block.
````

### Attempt 1: 1/1 (2.7 s)

````text
```sql
SELECT
    customer,
    COUNT(*) AS order_count,
    SUM(amount) AS total_amount
FROM
    orders
WHERE
    created_at BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY
    customer
HAVING
    SUM(amount) > 100
ORDER BY
    total_amount DESC,
    customer ASC;
```
````

### Attempt 2: 1/1 (1.7 s)

````text
```sql
SELECT
    customer,
    COUNT(*) AS order_count,
    SUM(amount) AS total_amount
FROM
    orders
WHERE
    created_at LIKE '2025-%'
GROUP BY
    customer
HAVING
    SUM(amount) > 100
ORDER BY
    total_amount DESC,
    customer ASC;
```
````

### Attempt 3: 1/1 (2.8 s)

````text
```sql
SELECT
    customer,
    COUNT(*) AS order_count,
    SUM(amount) AS total_amount
FROM
    orders
WHERE
    created_at BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY
    customer
HAVING
    SUM(amount) > 100
ORDER BY
    total_amount DESC,
    customer ASC;
```
````

## Predict: Python

### Prompt (same for all 3 attempts)

````text
What exactly does this Python program print?

```python
def f(x, acc=[]):
    acc.append(x)
    return len(acc)
print(f(1), f(2), f(3, []), f(4))
a = [1, 2, 3]
b = a
a += [4]
print(b, 7 // -2, -7 % 3, round(2.5), round(3.5))
print("".join(sorted("banana", reverse=True)), {1: "a", True: "b"})
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
1 2 1 3
[1, 2, 3, 4] -4 2 2 4
nnbaaa {1: 'b'}
````

### Attempt 1: exact (8.9 s)

````text
1 2 1 3
[1, 2, 3, 4] -4 2 2 4
nnbaaa {1: 'b'}
````

### Attempt 2: wrong (13.8 s)

````text
1 2 1 3
[1, 2, 3, 4] -4 2 2 4
nnbaaa {True: 'b'}
````

### Attempt 3: wrong (16.0 s)

````text
1 2 1 3
[1, 2, 3, 4] -4 2 2.0 4.0
nnbaaa {1: 'b'}
````

## Predict: JavaScript

### Prompt (same for all 3 attempts)

````text
What exactly does this JavaScript program print?

```javascript
console.log([10, 1, 2].sort().join(","));
console.log(typeof null, 0.1 + 0.2 === 0.3, [] + {});
const a = [1, 2, 3]; a.length = 1;
console.log(a, "5" - 2, "5" + 2, [..."héllo"].length);
let s = 0; for (const i in [7, 8, 9]) s += i; console.log(s);
console.log(parseInt("08px"), Number(""), null ?? "x", 0 || "y");
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
1,10,2
object false [object Object]
[ 1 ] 3 52 5
0012
8 0 x y
````

### Attempt 1: wrong (10.0 s)

````text
1,10,2
object false [object Object]
[1] 3 52 5
012
8 0 x y
````

### Attempt 2: exact (9.9 s)

````text
1,10,2
object false [object Object]
[ 1 ] 3 52 5
0012
8 0 x y
````

### Attempt 3: wrong (8.4 s)

````text
1,10,2
object false [object Object]
[1] 3 52 5
0012
8 0 x y
````

## Predict: TypeScript

### Prompt (same for all 3 attempts)

````text
What exactly does this TypeScript program print?

```typescript
enum Color { Red, Green = 5, Blue }
const o: { a?: { b?: number } } = {};
console.log(Color.Blue, Color[5], o.a?.b ?? "none");
const t = [1, "two", 3] as const;
const z = [0, null][0] as number | null;
console.log(t.length, typeof t[1], z ?? "zero", z || "zero");
class P { constructor(public x: number, private y = 2) {} sum() { return this.x + this.y; } }
console.log(new P(3).sum(), JSON.stringify(new P(1, 9)));
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
6 Green none
3 string 0 zero
5 {"x":1,"y":9}
````

### Attempt 1: exact (7.6 s)

````text
6 Green none
3 string 0 zero
5 {"x":1,"y":9}
````

### Attempt 2: exact (15.9 s)

````text
6 Green none
3 string 0 zero
5 {"x":1,"y":9}
````

### Attempt 3: wrong (6.1 s)

````text
6 Green none
3 string 0 zero
5 {"x":1}
````

## Predict: Bash

### Prompt (same for all 3 attempts)

````text
What exactly does this Bash program print?

```bash
x=5; y="$x"+1; echo $y $((x+1))
arr=(a "b c" d); echo ${#arr[@]} "${arr[1]}" "${arr[@]: -1}"
f() { local x=9; echo $x; }; f; echo $x
echo $(( 7 / 2 )) $(( -7 % 3 )) ${x:-unset} ${z:-unset}
s="hello.tar.gz"; echo ${s%.*} ${s%%.*} ${s#*.} ${#s}
[[ "abc" == a* ]] && echo yes || echo no
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
5+1 6
3 b c d
9
5
3 -1 5 unset
hello.tar hello tar.gz 12
yes
````

### Attempt 1: exact (21.4 s)

````text
5+1 6
3 b c d
9
5
3 -1 5 unset
hello.tar hello tar.gz 12
yes
````

### Attempt 2: exact (20.5 s)

````text
5+1 6
3 b c d
9
5
3 -1 5 unset
hello.tar hello tar.gz 12
yes
````

### Attempt 3: right apart from whitespace (12.5 s)

````text
5+1 6
3 b c d
9 5
3 -1 5 unset
hello.tar hello tar.gz 12
yes
````

## Predict: C

### Prompt (same for all 3 attempts)

````text
What exactly does this C program print?

```c
#include <stdio.h>
#include <string.h>
int main(void) {
    int a[] = {1, 2, 3, 4};
    int *p = a + 1;
    printf("%zu %d %d\n", sizeof a / sizeof a[0], p[1], *(p - 1));
    char s[] = "hello";
    printf("%zu %zu\n", sizeof s, strlen(s));
    printf("%d %d %d\n", 7 / -2, -7 % 3, (unsigned char)300);
    int i = 0;
    for (; i < 10; i += 3) ;
    printf("%d %x %o %5.1f|\n", i, 255, 8, 3.14159);
    return 0;
}
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
4 3 1
6 5
-3 -1 44
12 ff 10   3.1|
````

### Attempt 1: exact (26.0 s)

````text
4 3 1
6 5
-3 -1 44
12 ff 10   3.1|
````

### Attempt 2: exact (13.4 s)

````text
4 3 1
6 5
-3 -1 44
12 ff 10   3.1|
````

### Attempt 3: exact (9.3 s)

````text
4 3 1
6 5
-3 -1 44
12 ff 10   3.1|
````

## Predict: C++

### Prompt (same for all 3 attempts)

````text
What exactly does this C++ program print?

```cpp
#include <iostream>
#include <vector>
#include <map>
#include <string>
struct B { virtual std::string name() const { return "B"; } virtual ~B() = default; };
struct D : B { std::string name() const override { return "D"; } };
int main() {
    std::vector<int> v{5, 3, 8};
    v.push_back(1);
    std::map<std::string, int> m{{"b", 2}, {"a", 1}};
    m["c"];
    for (auto& [k, val] : m) std::cout << k << val << " ";
    std::cout << v.size() << "\n";
    D d; B& r = d; B copy = d;
    std::cout << r.name() << copy.name() << "\n";
    int x = 5; int& y = x; y += 2;
    std::cout << x << " " << (x > 6 ? "big" : "small") << " " << 7 / 2.0 << "\n";
}
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
a1 b2 c0 4
DB
7 big 3.5
````

### Attempt 1: right apart from whitespace (6.2 s)

````text
a1 b2 c0
4
DB
7 big 3.5
````

### Attempt 2: exact (8.2 s)

````text
a1 b2 c0 4
DB
7 big 3.5
````

### Attempt 3: exact (11.4 s)

````text
a1 b2 c0 4
DB
7 big 3.5
````

## Predict: Rust

### Prompt (same for all 3 attempts)

````text
What exactly does this Rust program print?

```rust
fn main() {
    let v = vec![3, 1, 2];
    let mut w = v.clone();
    w.sort();
    println!("{:?} {:?}", v, w);
    let s = String::from("héllo");
    println!("{} {}", s.len(), s.chars().count());
    let x: i32 = -7;
    println!("{} {} {}", x / 2, x % 3, x.rem_euclid(3));
    let o: Option<i32> = None;
    println!("{}", o.map(|n| n * 2).unwrap_or(-1));
    println!("{:>5}|{:<5}|{:^5}|", "a", "b", "c");
    let total: i32 = (1..=4).filter(|n| n % 2 == 0).map(|n| n * n).sum();
    println!("{}", total);
}
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
[3, 1, 2] [1, 2, 3]
6 5
-3 -1 2
-1
    a|b    |  c  |
20
````

### Attempt 1: exact (10.1 s)

````text
[3, 1, 2] [1, 2, 3]
6 5
-3 -1 2
-1
    a|b    |  c  |
20
````

### Attempt 2: exact (15.0 s)

````text
[3, 1, 2] [1, 2, 3]
6 5
-3 -1 2
-1
    a|b    |  c  |
20
````

### Attempt 3: exact (11.3 s)

````text
[3, 1, 2] [1, 2, 3]
6 5
-3 -1 2
-1
    a|b    |  c  |
20
````

## Predict: Ruby

### Prompt (same for all 3 attempts)

````text
What exactly does this Ruby program print?

```ruby
a = [3, 1, 2]
puts a.sort.inspect, a.inspect
puts a.map { |x| x * 2 }.sum
h = Hash.new(0)
"hello".each_char { |c| h[c] += 1 }
puts h["l"], h["z"]
puts 7 / 2, -7 / 2, 7.fdiv(2)
puts [1, 2, 3].each_slice(2).to_a.inspect
s = "abc"; t = s; t << "d"; puts s
puts [nil, 1, false, 2].compact.inspect
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
[1, 2, 3]
[3, 1, 2]
12
2
0
3
-4
3.5
[[1, 2], [3]]
abcd
[1, false, 2]
````

### Attempt 1: exact (5.8 s)

````text
[1, 2, 3]
[3, 1, 2]
12
2
0
3
-4
3.5
[[1, 2], [3]]
abcd
[1, false, 2]
````

### Attempt 2: exact (6.5 s)

````text
[1, 2, 3]
[3, 1, 2]
12
2
0
3
-4
3.5
[[1, 2], [3]]
abcd
[1, false, 2]
````

### Attempt 3: exact (7.5 s)

````text
[1, 2, 3]
[3, 1, 2]
12
2
0
3
-4
3.5
[[1, 2], [3]]
abcd
[1, false, 2]
````

## Predict: SQL (SQLite)

### Prompt (same for all 3 attempts)

````text
What exactly does this SQL (SQLite) program print? Run in the sqlite3 command-line shell with default settings (list mode, '|' separator, NULL shown as empty).

```sql
CREATE TABLE t(x INTEGER, y TEXT);
INSERT INTO t VALUES (1,'a'),(2,NULL),(3,'a'),(NULL,'b');
SELECT COUNT(*), COUNT(x), COUNT(y), SUM(x), AVG(x) FROM t;
SELECT y, COUNT(*) FROM t GROUP BY y ORDER BY y;
SELECT 7/2, 7/2.0, NULL = NULL, COALESCE(NULL, 'z'), 'a' || NULL;
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
4|3|3|6|2.0
|1
a|2
b|1
3|3.5||z|
````

### Attempt 1: wrong (30.7 s)

````text
4|3|3|6|2
|1
a|2
b|1
3.5|3.5||z|
````

### Attempt 2: wrong (19.4 s)

````text
4|3|3|6|2
|1
a|2
b|1
3|3.5||z|
````

### Attempt 3: wrong (23.4 s)

````text
4|3|3|6|2
|1
a|2
b|1
3.5|3.5||z|
````

## Predict: Go

### Prompt (same for all 3 attempts)

````text
What exactly does this Go program print?

```go
package main

import "fmt"

func main() {
	s := []int{1, 2, 3}
	t := s[:2]
	t = append(t, 99)
	fmt.Println(s, len(t), cap(t))
	m := map[string]int{"a": 1}
	v, ok := m["b"]
	fmt.Println(v, ok, 7/2, -7/2, -7%3)
	defer fmt.Println("deferred")
	for i := 0; i < 3; i++ {
		defer fmt.Print(i, " ")
	}
	fmt.Println("end")
}
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
[1 2 99] 3 3
0 false 3 -3 -1
end
2 1 0 deferred
````

### Attempt 1: exact (9.8 s)

````text
[1 2 99] 3 3
0 false 3 -3 -1
end
2 1 0 deferred
````

### Attempt 2: exact (11.9 s)

````text
[1 2 99] 3 3
0 false 3 -3 -1
end
2 1 0 deferred
````

### Attempt 3: wrong (16.4 s)

````text
[1 2 99] 3 3
0 false 3 -3 -1
end
deferred
2 1 0
````

## Predict: Kotlin

### Prompt (same for all 3 attempts)

````text
What exactly does this Kotlin program print?

```kotlin
data class P(val x: Int, val y: Int)

fun main() {
    val xs = listOf(3, 1, 2)
    println(xs.sorted().map { it * 2 })
    println(xs.fold(10) { acc, x -> acc - x })
    val s: String? = null
    println(s?.length ?: -1)
    println((1..10 step 3).toList())
    println(P(1, 2) == P(1, 2))
    println(P(1, 2).copy(y = 5))
    println(-7 / 2)
    println(-7 % 3)
    println("kotlin".substring(1, 3).uppercase())
}
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
[2, 4, 6]
4
-1
[1, 4, 7, 10]
true
P(x=1, y=5)
-3
-1
OT
````

### Attempt 1: wrong (4.7 s)

````text
[2, 4, 6]
4
-1
[1, 4, 7, 10]
true
P(x=1, y=5)
-3
-1
OL
````

### Attempt 2: exact (6.6 s)

````text
[2, 4, 6]
4
-1
[1, 4, 7, 10]
true
P(x=1, y=5)
-3
-1
OT
````

### Attempt 3: exact (5.4 s)

````text
[2, 4, 6]
4
-1
[1, 4, 7, 10]
true
P(x=1, y=5)
-3
-1
OT
````

## Predict: BASIC (QBasic)

### Prompt (same for all 3 attempts)

````text
What exactly does this BASIC (QBasic) program print? Run in QBasic / QB64, keeping PRINT's exact spacing.

```basic
DIM a(3)
FOR i = 1 TO 3
  a(i) = i * i
NEXT i
PRINT a(1); a(2); a(3)
s$ = "HELLO WORLD"
PRINT LEFT$(s$, 5); "-"; MID$(s$, 7, 3); "-"; RIGHT$(s$, 2)
PRINT LEN(s$); INSTR(s$, "O")
PRINT 7 \ 2; 7 MOD 3; INT(-2.5); 2 ^ 10
x = 5
GOSUB Twice
PRINT x
END
Twice:
  x = x * 2
  RETURN
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
 1  4  9
HELLO-WOR-LD
 11  5
 3  1 -3  1024
 10
````

### Attempt 1: wrong (10.0 s)

````text
149
HELLO-WOR-LD
115
311-31024
10
````

### Attempt 2: wrong (16.0 s)

````text
149
HELLO-WOR-LD
115
31-31024
10
````

### Attempt 3: wrong (9.7 s)

````text
149
HELLO-WOR-LD
115
31-31024
10
````

## Predict: PostgreSQL

### Prompt (same for all 3 attempts)

````text
What exactly does this PostgreSQL program print? Run with `psql -At` (unaligned, tuples only, '|' separator), PostgreSQL 17.

```sql
SELECT 7/2, 7/2.0, -7 % 3, 2^10, round(2.5), round(-2.5);
SELECT string_agg(x::text, ',' ORDER BY x DESC), count(*) FILTER (WHERE x > 1), array_agg(x ORDER BY x)
  FROM (VALUES (1),(3),(2)) v(x);
SELECT DISTINCT ON (g) g, n FROM (VALUES ('a',2),('a',1),('b',5)) t(g,n) ORDER BY g, n;
SELECT coalesce(x::text, 'null') FROM (VALUES (2),(NULL),(1)) v(x) ORDER BY x DESC;
SELECT 'abc' || NULL IS NULL, NULL = NULL IS NULL, length('héllo'), upper(substr('postgres', 2, 3));
SELECT sum(i) FROM generate_series(1, 10, 3) i;
```

Reply with only the exact output inside one fenced code block, nothing else.
````

### Expected output

````text
3|3.5000000000000000|-1|1024|3|-3
3,2,1|2|{1,2,3}
a|1
b|5
null
2
1
t|t|5|OST
22
````

### Attempt 1: wrong (28.2 s)

````text
3|3.5|-1|1024|3|-3
3,2,1|2|{1,2,3}
a|1
b|5
2
1
null
t|t|5|OST
22
````

### Attempt 2: wrong (22.7 s)

````text
3|3.5|-1|1024|3|-2
3,2,1|2|{1,2,3}
a|1
b|5
2
1
null
t|t|5|OST
22
````

### Attempt 3: wrong (26.7 s)

````text
3|3.5|2|8|3|-3
3,2,1|2|{1,2,3}
a|1
b|5
null
2
1
t|t|5|OST
22
````
