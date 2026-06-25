/*
 * C Lexer Grammar for ANTLR4
 * All token definitions for the C language.
 * Parser rules are in CParser.g4
 */

lexer grammar CLexer;

// ── Keywords ────────────────────────────────────────────────────────────────
Auto        : 'auto';
Break       : 'break';
Case        : 'case';
Char        : 'char';
Const       : 'const';
Continue    : 'continue';
Default     : 'default';
Do          : 'do';
Double      : 'double';
Else        : 'else';
Enum        : 'enum';
Extern      : 'extern';
Float       : 'float';
For         : 'for';
Goto        : 'goto';
If          : 'if';
Inline      : 'inline';
Int         : 'int';
Long        : 'long';
Register    : 'register';
Restrict    : 'restrict';
Return      : 'return';
Short       : 'short';
Signed      : 'signed';
Sizeof      : 'sizeof';
Static      : 'static';
Struct      : 'struct';
Switch      : 'switch';
Typedef     : 'typedef';
Union       : 'union';
Unsigned    : 'unsigned';
Void        : 'void';
Volatile    : 'volatile';
While       : 'while';

// ── C11 Keywords ─────────────────────────────────────────────────────────────
Alignas      : '_Alignas';
Alignof      : '_Alignof';
Atomic       : '_Atomic';
Bool         : '_Bool';
Complex      : '_Complex';
Generic      : '_Generic';
Imaginary    : '_Imaginary';
Noreturn     : '_Noreturn';
StaticAssert : '_Static_assert';
ThreadLocal  : '_Thread_local';

// ── GCC / MSVC Extension Keywords ────────────────────────────────────────────
Extension       : '__extension__';
BuiltinVaArg    : '__builtin_va_arg';
BuiltinOffsetof : '__builtin_offsetof';
Typeof          : '__typeof__';
M128            : '__m128';
M128d           : '__m128d';
M128i           : '__m128i';
Inline__        : '__inline__';
Stdcall         : '__stdcall';
Declspec        : '__declspec';
Cdecl           : '__cdecl';
Clrcall         : '__clrcall';
Fastcall        : '__fastcall';
Thiscall        : '__thiscall';
Vectorcall      : '__vectorcall';
Asm             : '__asm';
Asm__           : '__asm__';
Attribute       : '__attribute__';
Volatile__      : '__volatile__';

// ── Operators & Punctuation ──────────────────────────────────────────────────
LeftParen       : '(';
RightParen      : ')';
LeftBracket     : '[';
RightBracket    : ']';
LeftBrace       : '{';
RightBrace      : '}';
Less            : '<';
LessEqual       : '<=';
Greater         : '>';
GreaterEqual    : '>=';
LeftShift       : '<<';
RightShift      : '>>';
Plus            : '+';
PlusPlus        : '++';
Minus           : '-';
MinusMinus      : '--';
Star            : '*';
Div             : '/';
Mod             : '%';
And             : '&';
Or              : '|';
AndAnd          : '&&';
OrOr            : '||';
Caret           : '^';
Not             : '!';
Tilde           : '~';
Question        : '?';
Colon           : ':';
Semi            : ';';
Comma           : ',';
Assign          : '=';
StarAssign      : '*=';
DivAssign       : '/=';
ModAssign       : '%=';
PlusAssign      : '+=';
MinusAssign     : '-=';
LeftShiftAssign : '<<=';
RightShiftAssign: '>>=';
AndAssign       : '&=';
XorAssign       : '^=';
OrAssign        : '|=';
Equal           : '==';
NotEqual        : '!=';
Arrow           : '->';
Dot             : '.';
Ellipsis        : '...';

// ── Identifier ───────────────────────────────────────────────────────────────
Identifier
    :   IdentifierNondigit
        (   IdentifierNondigit
        |   Digit
        )*
    ;

fragment
IdentifierNondigit
    :   Nondigit
    |   UniversalCharacterName
    ;

fragment
Nondigit : [a-zA-Z_];

fragment
Digit : [0-9];

fragment
UniversalCharacterName
    :   '\\u' HexQuad
    |   '\\U' HexQuad HexQuad
    ;

fragment
HexQuad
    :   HexadecimalDigit HexadecimalDigit
        HexadecimalDigit HexadecimalDigit
    ;

// ── Constants ─────────────────────────────────────────────────────────────────
Constant
    :   IntegerConstant
    |   FloatingConstant
    |   CharacterConstant
    ;

fragment
IntegerConstant
    :   DecimalConstant IntegerSuffix?
    |   OctalConstant   IntegerSuffix?
    |   HexadecimalConstant IntegerSuffix?
    |   BinaryConstant
    ;

fragment BinaryConstant     : '0' [bB] [0-1]+;
fragment DecimalConstant    : NonzeroDigit Digit*;
fragment OctalConstant      : '0' OctalDigit*;
fragment HexadecimalConstant: HexadecimalPrefix HexadecimalDigit+;
fragment HexadecimalPrefix  : '0' [xX];
fragment NonzeroDigit       : [1-9];
fragment OctalDigit         : [0-7];
fragment HexadecimalDigit   : [0-9a-fA-F];

fragment
IntegerSuffix
    :   UnsignedSuffix LongSuffix?
    |   UnsignedSuffix LongLongSuffix
    |   LongSuffix UnsignedSuffix?
    |   LongLongSuffix UnsignedSuffix?
    ;

fragment UnsignedSuffix  : [uU];
fragment LongSuffix      : [lL];
fragment LongLongSuffix  : 'll' | 'LL';

fragment
FloatingConstant
    :   DecimalFloatingConstant
    |   HexadecimalFloatingConstant
    ;

fragment
DecimalFloatingConstant
    :   FractionalConstant ExponentPart? FloatingSuffix?
    |   DigitSequence ExponentPart FloatingSuffix?
    ;

fragment
HexadecimalFloatingConstant
    :   HexadecimalPrefix
        (HexadecimalFractionalConstant | HexadecimalDigitSequence)
        BinaryExponentPart FloatingSuffix?
    ;

fragment FractionalConstant
    :   DigitSequence? '.' DigitSequence
    |   DigitSequence '.'
    ;

fragment ExponentPart               : [eE] Sign? DigitSequence;
fragment Sign                       : [+-];
fragment HexadecimalFractionalConstant
    :   HexadecimalDigitSequence? '.' HexadecimalDigitSequence
    |   HexadecimalDigitSequence '.'
    ;
fragment BinaryExponentPart         : [pP] Sign? DigitSequence;
fragment HexadecimalDigitSequence   : HexadecimalDigit+;
fragment FloatingSuffix             : [flFL];

fragment
CharacterConstant
    :   '\'' CCharSequence '\''
    |   'L\'' CCharSequence '\''
    |   'u\'' CCharSequence '\''
    |   'U\'' CCharSequence '\''
    ;

fragment CCharSequence  : CChar+;
fragment CChar          : ~['\\\n] | EscapeSequence;

fragment
EscapeSequence
    :   SimpleEscapeSequence
    |   OctalEscapeSequence
    |   HexadecimalEscapeSequence
    |   UniversalCharacterName
    ;

fragment SimpleEscapeSequence       : '\\' ['"?abfnrtvz\\];
fragment OctalEscapeSequence        : '\\' OctalDigit OctalDigit? OctalDigit?;
fragment HexadecimalEscapeSequence  : '\\x' HexadecimalDigit+;

// ── DigitSequence (also used by parser via token) ────────────────────────────
DigitSequence : Digit+;

// ── String Literals ───────────────────────────────────────────────────────────
StringLiteral : EncodingPrefix? '"' SCharSequence? '"';

fragment EncodingPrefix : 'u8' | 'u' | 'U' | 'L';
fragment SCharSequence  : SChar+;
fragment SChar
    :   ~["\\\n]
    |   EscapeSequence
    |   '\\\n'
    |   '\\\r\n'
    ;

// ── Skipped tokens ────────────────────────────────────────────────────────────
ComplexDefine
    :   '#' Whitespace? 'define' ~[#]*  -> skip;

IncludeDirective
    :   '#' Whitespace? 'include' Whitespace?
        (('"' ~'"'+ '"') | ('<' ~'>'+ '>')) Whitespace? Newline -> skip;

AsmBlock
    :   '__asm' ~'{'* '{' ~'}'* '}'     -> skip;

ObjcDirective
    :   '@' ('import'|'interface'|'implementation'|'end'
             |'property'|'synthesize'|'dynamic'|'selector') -> skip;

LineAfterPreprocessing
    :   '#line' Whitespace* ~[\r\n]*    -> skip;

LineDirective
    :   '#' Whitespace? DecimalConstant ' ' StringLiteral ~[\r\n]* -> skip;

PragmaDirective
    :   '#' Whitespace? 'pragma' Whitespace ~[\r\n]* -> skip;

Whitespace  : [ \t]+        -> skip;
Newline     : ('\r' '\n'? | '\n') -> skip;
BlockComment: '/*' .*? '*/' -> skip;
LineComment : '//' ~[\r\n]* -> skip;
