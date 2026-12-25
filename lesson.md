can deleted files or photos still can recover even after deleting ?

Yes , 

### HOW ? 

KNOW SOME BASICS FIRST : 

---------------------------------------
FILE SIGNATURES : 
---------------------------------------

> EVERY FILE ON YOUR COMPUTER IS JUST A SEQUENCE OF BYTES 

> The extension (.jpg, .pdf) is only a label in the filename, and anyone can rename virus.exe to cute_cat.jpg

> So how can a program know what a file really is?

> 











------------------------------------
what is file really ? 
------------------------------------

when you open a photo, a pdf , or a song  your computer sees the same thing : a long list of numbers.

each number is between  0 to 255 

one suchh number is called a byte

so, a file looks like this inside : 
137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 13, 73, 72, 68, 82, ...

---------------------------------------------------
The Problem : if every file is just numbers, how does a program know whether the numbers are a picture or a pdf?
---------------------------------------------------

You might say "look at the extension" (.png, .pdf). But the extension is only part of the name. I can rename notes.pdf to notes.jpg and nothing inside the file changes. So the name can lie.

---------------------------------------------------
the solution : signature
---------------------------------------------------

The peaple who invent each file format made a rule 

"Every file of our type must begin with these specific numbers."

For example:

> Every PDF file starts with the numbers 37, 80, 68,70

> Every PNG file starts with 137, 80, 78, 71, 13, 10, 26, 10

These starting numbers are called a file signature or magic number

"Magic" because it feels like magic that a few bytes reveal the file type

So to detect a file's real type, you:

> Open the file
> Read the first few bytes
> Compare them to the known signatures

--------------------------------------------------
Hexadecimal 
--------------------------------------------------

Programmers often write byte values in hexadecimal (hex) instead of normal numbers.

> Normal numbers (decimal) use 10 digits: 0 to 9
> Hex uses 16 symbols: 0 to 9, then A, B, C, D, E, F

How to convert 0x89:

first digit 8 is worth 8 × 16 = 128
second digit 9 is worth 9
total = 128 + 9 = 137

0xFF: F = 15, so 15 × 16 + 15 = 255, the biggest possible byte.

* Why use hex? Because exactly two hex digits = one byte, so it's compact and neat. That's why file signatures are always written this way.

So 0x89 and 137 are the same number written differently.

--------------------------------------------------
What does bytes([0x89, 0x50, ...]) mean in Python?
--------------------------------------------------

break it into two parts : 

> [0x89, 0x50, 0x4E, ox47]    # a normal python list of numbers

> bytes([0x89, 0x50, 0x4E, ox47])    # converts that list into bytes object

A bytes object is python way of holding raw binary data 

when python prints bytes , if a byte matches a printable letter python shows the letter :

ex - print(bytes([0x50, 0x4B]))  # b'PK'

Why P and K? Because computers have a table (called ASCII) that says which number is which letter:

Number (hex)	Number (decimal)	Letter
   0x50	              80	           P
   0x4B	              75	           K
   0x4E	              78	           N
   0x47	              71	           G
   0x44	              68	           D
   0x46	              70	           F

So bytes([0x25, 0x50, 0x44, 0x46]) is the letters %PDF. The PDF signature is literally the text "%PDF".

The b before the quotes means "this is bytes, not normal text".

----------------------------------------------
reading the code sturucture 
----------------------------------------------

example : 

FILE_SIGNATURES = {
    # key : value
    'png': [bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])],
    'pdf': [bytes([0x25, 0x50, 0x44, 0x46])],
}

Three layer : 

> layer 1 : the dictionary { }
A dictionary is like a real dictionary : you look up a word (key) and get aits meaning (value)

> layer 2 : the list [ ]
The value is a list, because a file type can have more than one valid signature. 

ex - JPG has two : 'jpg': [bytes([0xFF, 0xD8, 0xFF, 0xE0]), bytes([0xFF, 0xD8, 0xFF, 0xE1])]

That means "a JPG starts with FF D8 FF E0 or FF D8 FF E1". Both are valid JPGs.
(E0 is the common JFIF type, E1 is the one cameras make, called EXIF.)


----------------------------------------------
using it walthrough
----------------------------------------------

Imagine you have a file mystery.png and you don't trust the name.

\# code 
with open('mystery.png', 'rb') as f:
    header = f.read(8)
'rb' means read in binary mode (give me raw bytes, not text)
f.read(8) reads the first 8 bytes of the file

Suppose the file is really a PNG. Then:

header == b'\x89PNG\r\n\x1a\n'

Now compare:

sig = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
header.startswith(sig)   # True

.startswith() asks: "Does the file begin with exactly these bytes?" If yes, it's a PNG.

Now suppose someone renamed a PDF to mystery.png. The first bytes will be %PDF, which doesn't match the PNG signature, so startswith returns False. You caught the fake.

-----------------------------------------------
the tricky part in this : 
-----------------------------------------------

ONE BIG PROBLEM : A signature does not always sit at the very start, and it is not always unique to one file type.

Your code assumed "one file type = one fixed set of starting bytes". For these three, that assumption breaks.

*******************
> TRICK PART 1 : 
*******************

look at these lines from the code: 
'zip':  [bytes([0x50, 0x4B, 0x03, 0x04])],
'docx': [bytes([0x50, 0x4B, 0x03, 0x04, 0x14, 0x00, 0x06, 0x00])],
'xlsx': [bytes([0x50, 0x4B, 0x03, 0x04, 0x14, 0x00, 0x06, 0x00])],
'pptx': [bytes([0x50, 0x4B, 0x03, 0x04, 0x14, 0x00, 0x06, 0x00])],

* Notice that the signatures for docx, xlsx and pptx are exactly identical. The code has no way to tell them apart.

Why are they identical?

Because a .docx file is not a special format. It is a normal ZIP file with a different name.

You can try this yourself: take any Word file, rename report.docx to report.zip, and open it. You will see folders and files inside:

report.docx (really a zip)
├── [Content_Types].xml
├── _rels/
├── docProps/
└── word/
    ├── document.xml     ← your actual text is here
    └── styles.xml

Excel and PowerPoint do the same thing, just with different contents:

File type	     What's inside the zip
.docx	           a word/ folder
.xlsx	           an xl/ folder
.pptx	           a ppt/ folder
plain .zip	         anything

* Since all of them are ZIPs, they all begin with the ZIP signature 50 4B 03 04 ("PK").

outside is the ZIP signature. The inside is word/, xl/ or ppt/.


What about the extra bytes 0x14, 0x00, 0x06, 0x00?
> The code author hoped these extra bytes would separate the types. But those bytes describe the zip's internal settings (version, flags). They are not related to Word, Excel or PowerPoint. Different programs write different values there, so this is not reliable.


Look at how the dictionary is ordered: 'zip' comes before 'docx'. A detection loop checks in order and stops at the first match

A real .docx starts with 50 4B 03 04, which matches 'zip' first, so the function returns 'zip' and never reaches 'docx'. So even the "more specific" signatures never get used.


*******************
> TRICK PART 2 : 
*******************

'mp4': [bytes([0x00, 0x00, 0x00, 0x18, 0x66, 0x74, 0x79, 0x70])]

That is 8 bytes: 00 00 00 18 followed by 66 74 79 70

what those bytes mean:
> An MP4 file is built from boxes (also called atoms). Every box begins with two parts:

> | 4 bytes: SIZE of this box | 4 bytes: TYPE of this box | ...content... |

> MP4 is usually called ftyp ("file type")

Position:   0  1  2  3 | 4  5  6  7 | 8  9  10 11 | ...
Bytes:     00 00 00 18 | 66 74 79 70 | 69 73 6F 6D | ...
            └─ size ──┘  └─ "ftyp" ─┘  └─ "isom" ─┘


Bytes 0 to 3: 00 00 00 18 is the number 24, meaning "this box is 24 bytes long".
Bytes 4 to 7: 66 74 79 70 is the text ftyp.
Bytes 8 to 11: 69 73 6F 6D is the text isom, the "brand" of MP4.

Where is the problem?

> The code hardcodes the size as 0x18 (24). But the size is not a fixed constant. It depends on how many extra brand names are listed in the box. Different programs create different sizes:

>File from camera A:   00 00 00 18  66 74 79 70 ...   (size 24)
>File from software B: 00 00 00 20  66 74 79 70 ...   (size 32)
>File from phone C:    00 00 00 1C  66 74 79 70 ...   (size 28)

> All three are valid MP4s, but your code only accepts the first. It would call the other two "unknown". This is like deciding that every book must have exactly 300 pages.


*******************
> TRICK PART 3 : 
*******************







------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------


what is file carving?
> imagine a damaged hardrive or a deleted fiels situation. the file name and the folder structure are gone , and all that is left is a huge bytes of raw bytes:

> ...random bytes... [PNG start]....data....[PNG end] ...random bytes... [PDF start]....data....[PDF end]...

> A recovery tool scans through this raw data and does the following:
>> Finds a start signature (like %PDF). This is the first part of your code.
>> Finds where the file ends (the trailer).
>> Cuts out the bytes between start and end and saves them as a recovered file.

-------------------------------------------------------------------
PART A : VALIDATION_PATTERNS
-------------------------------------------------------------------
