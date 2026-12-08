"""Output-prediction snippets. Expected output: computed by running, except Go/Kotlin (hand-derived)."""

PREDICT = {}

PREDICT["Python"] = ("python", r'''
def f(x, acc=[]):
    acc.append(x)
    return len(acc)
print(f(1), f(2), f(3, []), f(4))
a = [1, 2, 3]
b = a
a += [4]
print(b, 7 // -2, -7 % 3, round(2.5), round(3.5))
print("".join(sorted("banana", reverse=True)), {1: "a", True: "b"})
''')

PREDICT["JavaScript"] = ("javascript", r'''
console.log([10, 1, 2].sort().join(","));
console.log(typeof null, 0.1 + 0.2 === 0.3, [] + {});
const a = [1, 2, 3]; a.length = 1;
console.log(a, "5" - 2, "5" + 2, [..."héllo"].length);
let s = 0; for (const i in [7, 8, 9]) s += i; console.log(s);
console.log(parseInt("08px"), Number(""), null ?? "x", 0 || "y");
''')

PREDICT["TypeScript"] = ("typescript", r'''
enum Color { Red, Green = 5, Blue }
const o: { a?: { b?: number } } = {};
console.log(Color.Blue, Color[5], o.a?.b ?? "none");
const t = [1, "two", 3] as const;
const z = [0, null][0] as number | null;
console.log(t.length, typeof t[1], z ?? "zero", z || "zero");
class P { constructor(public x: number, private y = 2) {} sum() { return this.x + this.y; } }
console.log(new P(3).sum(), JSON.stringify(new P(1, 9)));
''')

PREDICT["Bash"] = ("bash", r'''
x=5; y="$x"+1; echo $y $((x+1))
arr=(a "b c" d); echo ${#arr[@]} "${arr[1]}" "${arr[@]: -1}"
f() { local x=9; echo $x; }; f; echo $x
echo $(( 7 / 2 )) $(( -7 % 3 )) ${x:-unset} ${z:-unset}
s="hello.tar.gz"; echo ${s%.*} ${s%%.*} ${s#*.} ${#s}
[[ "abc" == a* ]] && echo yes || echo no
''')

PREDICT["C"] = ("c", r'''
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
''')

PREDICT["C++"] = ("cpp", r'''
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
''')

PREDICT["Rust"] = ("rust", r'''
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
''')

PREDICT["Ruby"] = ("ruby", r'''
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
''')

PREDICT["SQL (SQLite)"] = ("sql", r'''
CREATE TABLE t(x INTEGER, y TEXT);
INSERT INTO t VALUES (1,'a'),(2,NULL),(3,'a'),(NULL,'b');
SELECT COUNT(*), COUNT(x), COUNT(y), SUM(x), AVG(x) FROM t;
SELECT y, COUNT(*) FROM t GROUP BY y ORDER BY y;
SELECT 7/2, 7/2.0, NULL = NULL, COALESCE(NULL, 'z'), 'a' || NULL;
''')

PREDICT["Go"] = ("go", r'''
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
''')
GO_EXPECTED = "[1 2 99] 3 3\n0 false 3 -3 -1\nend\n2 1 0 deferred"

PREDICT["Kotlin"] = ("kotlin", r'''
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
''')
KOTLIN_EXPECTED = "[2, 4, 6]\n4\n-1\n[1, 4, 7, 10]\ntrue\nP(x=1, y=5)\n-3\n-1\nOT"

PREDICT["BASIC (QBasic)"] = ("basic", r'''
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
''')
# QBasic prints numbers with a leading space (or "-") and a trailing space.
BASIC_EXPECTED = " 1  4  9\nHELLO-WOR-LD\n 11  5\n 3  1 -3  1024\n 10"

PREDICT["PostgreSQL"] = ("sql", r'''
SELECT 7/2, 7/2.0, -7 % 3, 2^10, round(2.5), round(-2.5);
SELECT string_agg(x::text, ',' ORDER BY x DESC), count(*) FILTER (WHERE x > 1), array_agg(x ORDER BY x)
  FROM (VALUES (1),(3),(2)) v(x);
SELECT DISTINCT ON (g) g, n FROM (VALUES ('a',2),('a',1),('b',5)) t(g,n) ORDER BY g, n;
SELECT coalesce(x::text, 'null') FROM (VALUES (2),(NULL),(1)) v(x) ORDER BY x DESC;
SELECT 'abc' || NULL IS NULL, NULL = NULL IS NULL, length('héllo'), upper(substr('postgres', 2, 3));
SELECT sum(i) FROM generate_series(1, 10, 3) i;
''')
POSTGRES_EXPECTED = "3|3.5000000000000000|-1|1024|3|-3\n3,2,1|2|{1,2,3}\na|1\nb|5\nnull\n2\n1\nt|t|5|OST\n22"
