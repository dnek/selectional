# Selectional [![PyPI](https://img.shields.io/pypi/v/selectional)](https://pypi.org/project/selectional/)

<img src="https://raw.githubusercontent.com/dnek/selectional/main/assets/selectional_256.png" height="64px" alt="Selectional logo">

A selection-driven [esolang](https://en.wikipedia.org/wiki/Esoteric_programming_language).

[日本語 (Japanese)](https://github.com/dnek/selectional/blob/main/README_ja.md)

## Overview

Selectional is a programming language in which parts of the code are repeatedly selected and executed to rewrite the code itself.
The output is exactly the code that remains when execution ends.

For example, the following code (including the trailing newline) outputs `Hello, World!` followed by a newline.

```
4],#Hello, World!
```

First, each character from `4` through the newline is added to the command queue.
`4]` selects the first four characters of the code (`4],#`), and `,` deletes them. Deleting characters from the code does not affect the characters already in the queue.
Next, `#` discards all the remaining commands.
Both the queue and the selection are now empty, so no further commands are supplied and the program terminates.
The remaining string is then output.

## Language specifications

### Design philosophy

Selectional is designed to be a fun esolang built around operations on selected parts of a string.

### Syntax rules

In Selectional, **code** is a single Unicode string.
The code used to initialize a program is called **source code**.
Any string is valid code, and there are no syntax errors.
Each Unicode code point counts as one character.

A **line** is a part of the code obtained by splitting it immediately after each `\n`.
For example, `ab\n` consists of two lines, `ab\n` and the empty string. Empty code consists of one empty line.

### State

Each program has its own state, as shown in the table below.

| State              | Type                                     | Initial value                                             |
| ------------------ | ---------------------------------------- | --------------------------------------------------------- |
| **code**           | Unicode string                           | Source code                                               |
| **start position** | Signed integer                           | `0`                                                       |
| **end position**   | Signed integer                           | Number of characters in the first line of the source code |
| **variables**      | 26 signed integers named `a` through `z` | `0` for each                                              |
| **command queue**  | First-in, first-out queue of characters  | Empty                                                     |
| **pending result** | Signed integer or `null`                 | `null`                                                    |

### Clipboard

The **clipboard** holds a single Unicode string. To **copy** a string is to overwrite the clipboard with that string.
Each **subprogram** invoked by `!` initializes its own state as shown in the table above and shares only the clipboard with its caller.

To **consume** the pending result is to take its value and reset it to `null`.
To **flush** the pending result is to consume it, convert its value to a decimal string, and copy that string.
This decimal representation must match the regular expression `/0|-?[1-9][0-9]*/` in full.

### Selection

A string of length `n` has `n + 1` positions, including the beginning, the gaps between characters, and the end. These positions are numbered in order from `0` to `n`.
The **normalized position** of a signed integer is the least non-negative remainder obtained by dividing it by `n + 1`. For example, `-1` refers to the end of the string.

Normalizing the start and end positions gives the **normalized start position** and **normalized end position**, respectively. The ordered pair of these two values is called the **selector**.
Normalization does not change the values of the start and end positions stored by the program.

The **selection** is the string obtained by reading from the normalized start position toward the normalized end position.
If the normalized start position is greater than the normalized end position, the selection is **inverted**.
If the two positions are equal, the selection is empty and is not inverted.

To **select** a range of code, set the start and end positions to the normalized positions of its left and right boundaries, respectively.
If the selection was inverted before the operation, preserve its direction by setting the start position to the right boundary and the end position to the left boundary.
To select a range of length `0`, set both the start and end positions to the normalized position of that range.

### Interpreter behavior

The interpreter copies the input string to the clipboard, initializes a program with the source code, and executes it.
When execution ends, the interpreter writes the program's return value to standard output.

### Program execution flow

Check the following conditions in order and perform only the first applicable action. Repeat until execution ends.

1. If the command queue is not empty, dequeue the first character and execute the corresponding command.
2. If the pending result is not `null`, flush it.
3. If the selection is not empty, add each character of the current selection to the command queue in order.
4. Otherwise, return the current code and terminate.

Changes to the code or selection do not affect characters already in the queue.

### Command execution flow

1. If the character cannot be executed, stop processing this command without changing the pending result.
2. Handle the pending result according to whether the command takes an argument.
   - If the command takes an argument, consume the pending result and use its value as the argument. If the pending result is `null`, use `-1` instead.
   - If the command takes no argument, flush the pending result if it is not `null`.
3. Execute the command. If it returns a value, assign that value to the pending result.

### Command list

All Unicode characters are commands.
Operations on the start and end positions use their values before normalization.

| Character                           | Summary                          | Arg | Return | Execution details                                                                                                                              |
| ----------------------------------- | -------------------------------- | --- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `'`                                 | Get code point                   | -   | Yes    | Dequeue the first character and return its Unicode code point. If the queue is empty, return `-1`.                                             |
| `"`                                 | String literal                   | -   | -      | Dequeue characters until the queue is empty or a `"` is dequeued. Copy them as a string, excluding the closing `"`.                            |
| `` ` ``                             | Raw string literal               | -   | -      | Dequeue all remaining characters in order and copy them as a single string.                                                                    |
| `#`                                 | Comment out                      | -   | -      | Discard all remaining characters in the queue.                                                                                                 |
| `$`                                 | Parse integer                    | -   | Yes    | Convert the prefix of the selection matching `/^\s*[+-]?[0-9]+/` (ASCII) to a decimal integer and return it. If there is no match, return `0`. |
| `!`                                 | Execute subprogram               | -   | -      | Execute a subprogram with the selection as its source code and copy its return value.                                                          |
| `?`                                 | Copy from character set          | -   | -      | Normalize the start and end positions using the length of the Unicode character set and copy the resulting selection from that set.            |
| `.`                                 | Cut                              | -   | -      | Copy the selection, then delete it and select a range of length `0` at the point of deletion.                                                  |
| `:`                                 | Copy                             | -   | -      | Copy the selection.                                                                                                                            |
| `,`                                 | Delete                           | -   | -      | Delete the selection and select a range of length `0` at the point of deletion.                                                                |
| `;`                                 | Paste                            | -   | -      | Replace the selection with the clipboard contents and select the pasted range. If the selection is inverted, paste in reverse order.           |
| `[`                                 | Set start position               | Yes | -      | Set the start position to the argument.                                                                                                        |
| `]`                                 | Set end position                 | Yes | -      | Set the end position to the argument.                                                                                                          |
| `_`                                 | Select line                      | Yes | -      | Select the line containing the normalized position of the argument. At a line boundary, select the following line.                             |
| `~`                                 | Select all                       | -   | -      | Select the entire code.                                                                                                                        |
| `@`                                 | Search                           | -   | -      | Read the code from the beginning, or backwards from the end if the selection is inverted. Select the first range that matches the selection.   |
| `\`                                 | Swap positions                   | -   | -      | Swap the values of the start and end positions.                                                                                                |
| `(`                                 | Get start position               | -   | Yes    | Return the value of the start position.                                                                                                        |
| `)`                                 | Get end position                 | -   | Yes    | Return the value of the end position.                                                                                                          |
| `{`                                 | Add to start position            | Yes | -      | Add the argument to the start position.                                                                                                        |
| `}`                                 | Add to end position              | Yes | -      | Add the argument to the end position.                                                                                                          |
| `+`                                 | Sum                              | -   | Yes    | Return the sum of the start and end positions.                                                                                                 |
| `-`                                 | Difference                       | -   | Yes    | Subtract the end position from the start position and return the difference.                                                                   |
| `*`                                 | Product                          | -   | Yes    | Return the product of the start and end positions.                                                                                             |
| `/`                                 | Quotient                         | -   | Yes    | Return the quotient from floor division of the start position by the end position.                                                             |
| `%`                                 | Remainder                        | -   | Yes    | Return the remainder from floor division of the start position by the end position.                                                            |
| `=`                                 | Equal to                         | -   | Yes    | Return `1` if the start position equals the end position, or `0` otherwise.                                                                    |
| `<`                                 | Less than                        | -   | Yes    | Return `1` if the start position is less than the end position, or `0` otherwise.                                                              |
| `>`                                 | Greater than                     | -   | Yes    | Return `1` if the start position is greater than the end position, or `0` otherwise.                                                           |
| `&`                                 | Bitwise AND                      | -   | Yes    | Return the bitwise AND of the start and end positions.                                                                                         |
| `\|`                                | Bitwise OR                       | -   | Yes    | Return the bitwise OR of the start and end positions.                                                                                          |
| `^`                                 | Bitwise XOR                      | -   | Yes    | Return the bitwise XOR of the start and end positions.                                                                                         |
| `0` - `9`                           | Numeric literal                  | -   | Yes    | Return the single-digit integer represented by the character.                                                                                  |
| `A` - `Z`                           | Get variable                     | -   | Yes    | Return the value of the variable named by the lowercase form of the character.                                                                 |
| `a` - `z`                           | Assign to variable               | Yes | -      | Assign the argument to the variable named by the character.                                                                                    |
| `\t`, `\n`, `\v`, `\f`, `\r`, space | Whitespace                       | -   | -      | Flush the pending result if there is one. Take no further action.                                                                              |
| Other ASCII characters              | Non-whitespace control character | -   | -      | This character cannot be executed. The pending result, if any, is not flushed.                                                                 |
| Non-ASCII characters                | Character literal                | -   | -      | Copy the character to the clipboard.                                                                                                           |

#### Searching and pasting with an inverted selection

Suppose the code is `ab-ab`, the start position is `-4`, and the end position is `0`.
The command queue contains `@;`, the clipboard holds `XY`, and the pending result is `null`.

The selector is `(2, 0)`, so the first `ab` is read in reverse, giving the selection `ba`.

- When `@` is executed, the search starts at the end and matches `b` followed by `a`. The selector becomes `(5, 3)`, and the selection remains `ba`.
- Next, `;` pastes `XY`, changing the code to `ab-YX`. The selection is still inverted after the paste, so it is now `XY`.

If the selection is empty, `@` selects a range of length `0` at the beginning of the code.
In this case, `;` inserts the clipboard contents at the selected position.

#### Unicode character set

The **Unicode character set** referenced by `?` is a string of all code points from `U+0000` through `U+10FFFF` in ascending order, with a total length of `0x110000`.
It includes the surrogate range (`U+D800` through `U+DFFF`).
`?` normalizes the start and end positions modulo `0x110001`. The selected range in the code remains unchanged.

#### Floor division

In **floor division** of an integer `a` by an integer `b` (where `b ≠ 0`), the greatest integer less than or equal to `a ÷ b` is the quotient `q`, and `a − b × q` is the remainder.
The following table gives some examples.

| Dividend `a` | Divisor `b` | Quotient `/` | Remainder `%` |
| -----------: | ----------: | -----------: | ------------: |
|            5 |           3 |            1 |             2 |
|           -4 |           3 |           -2 |             2 |
|            5 |          -3 |           -2 |            -1 |
|           -4 |          -3 |            1 |            -1 |

### Processor implementation

The stack size and the range of signed integers depend on the implementation. Implementations should preferably use 64-bit or multiple-precision signed integers.

If a runtime error such as division by zero, stack overflow, or arithmetic overflow occurs, the processor should terminate the process immediately with an error.
Nothing further is written to standard output after the error occurs.

## Reference implementation

The reference implementation runs on Python 3.12.3 or later.

### Install

[uv](https://docs.astral.sh/uv/) is recommended for installation.
To install from PyPI, use the following command.

```sh
uv tool install selectional
```

To install from source, run the following commands.

```sh
git clone https://github.com/dnek/selectional
cd selectional
uv tool install -e .
```

### Usage

Run `selectional` with the path to the source file.
Run the following examples from the root of this repository.

```sh
selectional examples/hello.selectional
```

Use `-i` to specify the path to the input file or `-e` to specify the input string directly.
If you specify both, `-i` takes precedence. If you specify neither, the input is the empty string.

Both the source file and the input file are read as UTF-8 without converting line endings.

```sh
selectional examples/cat.selectional -i examples/cat.selectional
selectional examples/cat.selectional -e "meow🐱"
selectional examples/fizzbuzz.selectional -e 100
```

With `-d`, the execution state is displayed on standard error. Each press of the Enter key advances execution by one step. You can also specify a number of steps to skip.

```sh
selectional examples/hello.selectional -d
```

### Uninstall

```sh
uv tool uninstall selectional
```

## Source code examples

- [hello.selectional](https://github.com/dnek/selectional/blob/main/examples/hello.selectional) outputs `Hello, World!\n`, including the trailing newline.
- [cat.selectional](https://github.com/dnek/selectional/blob/main/examples/cat.selectional) outputs the input unchanged.
  `;` replaces the entire code with the input, and `[` sets the start position to `-1` (the end), leaving the selection empty.
- [az.selectional](https://github.com/dnek/selectional/blob/main/examples/az.selectional) outputs the lowercase letters from `a` through `z`.
  `?` copies the characters with code points `97` through `122`, `~;` replaces the entire code with those characters, and `0]` makes the selection empty.
- [quine.selectional](https://github.com/dnek/selectional/blob/main/examples/quine.selectional) is a zero-byte program. The selection is empty from the start, so it returns the empty string, identical to its source code, and terminates immediately.
- [operations.selectional](https://github.com/dnek/selectional/blob/main/examples/operations.selectional) writes the results of binary operations into the code. It intentionally leaves parts of the source code in the output.
- [fizzbuzz.selectional](https://github.com/dnek/selectional/blob/main/examples/fizzbuzz.selectional) outputs FizzBuzz from `1` through the positive integer given as input. Without input, it never terminates.
- [bf.selectional](https://github.com/dnek/selectional/blob/main/examples/bf.selectional) executes a [Brainf*ck](https://en.wikipedia.org/wiki/Brainfuck) program. You can read an explanation of its specific behavior by executing the following.

  ```sh
  selectional examples/bf.selectional -i examples/bf_cat.txt
  ```

### Why `az.selectional` ends with `0]`

At first glance, it seems possible to save one character by replacing the final `0]` with the last command in `cat.selectional` (`[`).
However, changing the character count inverts the selection, so the lowercase letters are pasted in reverse order and the program never terminates.

First, `'a['{]` sets the start position to the code point of `a` (`97`) and the end position to the code point of `{` (`123`).
Both versions then use `?` to copy the same string of lowercase letters in ascending order.

What differs at this point is which of the two normalized positions is greater.

| Ending | Code length | Normalized start position | Normalized end position | Comparison |
| ------ | ----------: | ------------------------- | ----------------------- | ---------- |
| `0]`   |          11 | `97 % 12 = 1`             | `123 % 12 = 3`          | `1 < 3`    |
| `[`    |          10 | `97 % 11 = 9`             | `123 % 11 = 2`          | `9 > 2`    |

Next, `~` selects the entire code and `;` pastes the string. Both preserve the direction of the selection.
As a result, the original code is replaced in full by a string of lowercase letters in ascending order, but in the shorter version the letters are in descending order.

In the original code, the selector becomes `(0, 26)` after the paste.
When `0]` sets the end position to `0`, the selection becomes empty and the program terminates.

In the shorter version, the selector becomes `(26, 0)` after the paste, so the selection is inverted.
Even when `[` sets the start position to `-1`, the normalized start position remains `26` and the selection does not become empty.
The program then repeatedly executes the variable assignments `a` through `z` and never terminates.

To output the letters in descending order and terminate the program, replace the final `[` with `]`.

## Awards

- [2026 Obfuscated Programming Language Design Contest](https://yhara.github.io/nandoku/)
[5th place](https://github.com/yhara/nandoku#top-5) ("Most volatile")
  -  [(Japanese) Blog article](https://blog.dnek.net/entry/2026/12/24/192633)

## Author

[**DNEK**](https://github.com/dnek)

## License

[MIT License](https://github.com/dnek/selectional/blob/main/LICENSE)
