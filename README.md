# INTRODUCTION

This project is the demonstration of digital forensic , 

> wait what is digital forensic ?

>> forensic : it is the application of scintific methods and investigation techniques to analyze evidence and eastablish facts for legal or cvil proceding 
>> digital forensic : digital foensic is a specilized branch of forensic science focussed on the identification , preservation , extraction and analysis of electronic evidence or data from digital devices, netowrks , and storage media




# so can deleted files or photos still can recover even after deleting ?

YES



# what is file signatures ? 

> every file on your computer is just a sequence of bytes 

> The extension (.jpg, .pdf) is only a label in the filename, and anyone can rename virus.exe to cute_cat.jpg

> so how a file does really distinguish ? :  the answer is File signatures 

> file signature are those magic number or bytes that is under the beneth of any file that distinguish the files from each other




# what file really is ? 

> when you open a image, pdf, song , computer sees the same thing : a long list of numbers.

> each number is between 0 to 255

> one such number called byte

> so, a file looks like this inside : 137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 13, 73, 72, 68, 82, ...

> so if the file is just a sequence of number then how program knows that its a pdf, image or what ? :     You might say "look at the extension" (.png, .pdf). But the extension is only part of the name. I can rename notes.pdf to notes.jpg and nothing inside the file changes. So the name can lie.



# the solution : signature

> The peaple who invent each file format made a rule    :   "Every file of our type must begin with these specific numbers."

> for example : Every PDF file starts with the numbers 37, 80, 68,70

> these numbers are called file signatures or magic numbers

> As these numbers is "magic" , reveals the file type 

> So to detect a file's real type, you:
a. Open the file
b. Read the first few bytes
c. Compare them to the known signatures


> File signatures, also referred to as magic numbers, are unique identifiers that allow operating systems and software applications to recognize and classify specific file types. They consist of a fixed sequence of bytes at the beginning or end of a file, which can be viewed using a hex editor.




# Hexadecimal

> Programmers often write byte values in hexadecimal (hex) instead of normal numbers.

> Normal numbers (decimal) use 10 digits: 0 to 9
> Hex uses 16 symbols: 0 to 9, then A, B, C, D, E, F

How to convert 0x89:

first digit 8 is worth 8 × 16 = 128
second digit 9 is worth 9
total = 128 + 9 = 137

0xFF: F = 15, so 15 × 16 + 15 = 255, the biggest possible byte.


> Why use hex ? : Because exactly two hex digits = one byte, so it's compact and neat. That's why file signatures are always written this way.

> 0x89 and 137 are the same number written differently.


# What does bytes([0x89, 0x50, ...]) mean in Python?

break it into two parts : 

> [0x89, 0x50, 0x4E, ox47]    # a normal python list of numbers

> bytes([0x89, 0x50, 0x4E, ox47])    # converts that list into bytes object

> A bytes object is python way of holding raw binary data 

> when python prints bytes , if a byte matches a printable letter python shows the letter :

> ex - print(bytes([0x50, 0x4B]))  # b'PK'

> Why P and K? Because computers have a table (called ASCII) that says which number is which letter:
"""
Number (hex)	Number (decimal)	Letter
   0x50	              80	           P
   0x4B	              75	           K
   0x4E	              78	           N
   0x47	              71	           G
   0x44	              68	           D
   0x46	              70	           F
"""

> So bytes([0x25, 0x50, 0x44, 0x46]) is the letters %PDF. The PDF signature is literally the text "%PDF".

> The b before the quotes means "this is bytes, not normal text".


# reading inside the code structure 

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


# using the signature for detecting the file trust 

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


# the tricky part 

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

What the code says
python
'avi': [bytes([0x52, 0x49, 0x46, 0x46])],

52 49 46 46 is the text RIFF.

What is RIFF?

RIFF is not a file type. It is a container style, like "a shipping box design" that several formats reuse. Many different file types are built on RIFF:

File	Starts with
AVI video	RIFF
WAV audio	RIFF
WebP image	RIFF

So if your code only checks for RIFF, then a .wav song and a .webp image will be reported as 'avi'. That is a false match.

How to tell them apart

A RIFF file has this layout:

Position:   0  1  2  3 | 4  5  6  7 | 8  9  10 11 | ...
Bytes:     52 49 46 46 | xx xx xx xx | 41 56 49 20 | ...
            └ "RIFF" ─┘  └─ size ──┘   └ "AVI " ─┘
Bytes 0 to 3: RIFF, the same for every RIFF-based file.
Bytes 4 to 7: the size of the file. This changes for every file, so we ignore it.
Bytes 8 to 11: the real format name, which is the part that identifies the file.

The format name at position 8 is:

Format	Bytes at position 8 to 11	As text
AVI	41 56 49 20	AVI  (note the trailing space)
WAV	57 41 56 45	WAVE
WebP	57 45 42 50	WEBP




# varoious file signature

![alt text](image.png)
![alt text](image-1.png)



# how are file signature used in Data recovery 

> When a file is lost or accidentally deleted, recovering it often depends on the ability to identify its file signature through a process known as file carving.

> wait , what is file carving ?  :  File carving is a forensic technique used to recover files based solely on their intrinsic data, without any reference to an underlying file system. This method involves scanning a data storage medium—like a hard drive or a memory card—directly for known file signatures.

> The success of file carving depends on several factors, including the type of file, the size of the file, and the level of fragmentation. In some cases, file carving may only be able to recover fragments of files. However, even partial file recovery can be valuable, as it may allow you to salvage some of your lost data.

> File carving is particularly useful in situations where the file system has been damaged or corrupted, or where files have been deleted or lost without any record of their previous location.




# how to recover the file based on file signature ?

> In theory, you could recover lost files using just a hex editor and your knowledge of file signatures. The process would go like this: open your drive in the hex editor, scroll through billions of hexadecimal values, spot a familiar pattern like 89 50 4E 47 0D 0A 1A 0A (a PNG image), then manually copy everything from that point until you hit the file’s end. Sounds good, right?

> Wrong. This method is like trying to find a specific pin in an grass — theoretically possible, but practically its insane. A typical 1 TB drive holds about a trillion bytes. Scanning that much data by eye, recognizing patterns, and manually extracting files? You’d need several lifetimes, superhuman focus, and probably a lot of chai.

> some data recovery tool:

![alt text](image-2.png)

> As you can see, most data recovery solutions combine signature-based recovery with file system-based recovery.

> what is file system based recovery ?

>> Every storage drive uses a file system (like NTFS, FAT32, or ext4) that acts like a book's table of contents. It stores metadata—such as file names, folder paths, sizes, timestamps, and exact sector locations—in special structures (e.g., the Master File Table in NTFS).
>> How it works: When you delete a file, the operating system usually doesn't erase the actual data right away. Instead, it marks the file's entry in the file system table as "deleted" or "free space." A file system-based tool reads these damaged or deleted metadata entries to locate and reassemble the file.
>> Pros: Very fast; restores original file names, folder structures, and timestamps; easily handles fragmented files (files split across different parts of the drive).
>> cons: Fails if the file system metadata is overwritten, corrupted, or wiped during a full format.

> what is signature based recovery ?

>> Signature-based recovery completely bypasses the file system's "table of contents" and treats the storage device as one long stream of raw bytes.
>> How it works: It scans the raw bytes sector-by-sector looking for specific byte patterns—called magic numbers or file signatures—that mark the start (header) and sometimes the end (footer) of a file type. For example, a JPEG starts with FF D8 FF and ends with FF D9. Once a header is found, the tool extracts the bytes until it hits the footer or a maximum size limit.
>> Pros: Works even when the file system is heavily corrupted, missing, or reformatted.
>> cons: Slower because it must scan the entire drive; loses original file names and folder paths (files are usually saved as file_001.jpg); struggles with fragmented files because it assumes file data is stored in one continuous block.



> just tlike this other : 
>> Structure-Based (Semantic) Carving
>> Content-Based (Statistical / Entropy) Recovery
>> Fragment-Aware (Smart) Carving
>> Partition-Table Recovery


> The combined approach offers the highest chances of recovering your data. File system-based recovery utilizes the file system’s records to locate deleted files, often restoring the original filenames and folder structure. On the other hand, signature-based recovery digs deeper, finding files even when the file system is damaged, but without their original names and locations.



> however a proper signature based tool focuses solely on signature-based recovery. This laser focus allows it to support a vast number of file formats, making it a powerful tool for recovering data from heavily damaged storage devices. However, it will never be able to recover filenames or folder structures.



# signature based recovery has its limit 

> The biggest issue—one we’ve already mentioned in this article briefly but whose importance can’t be stressed enough—is that it’s not possible to recover filenames and file paths while relying solely on signatures. That’s because this information is stored in the file system, not the file itself. If the file system If the file system is corrupted or overwritten, signature-based recovery will still find your files, but they will have random names assigned to them by the recovery software.

> Remember those signatures we showed you earlier, such as FF D8 FF (JPG) or 00 00 01 BA (MPEG video)? Well, it’s easily possible for a random part of a file, such as a small region of a photo, to include these same exact sequences of bytes. This can confuse less capable data recovery software and lead to false positives. The software will recover what looks like a legitimate file, but the file will be impossible to open, and you might easily waste hours trying to make it work.

> Another limitation of signature-based recovery has to do with fragmentation. Modern operating systems and storage devices store data in non-contiguous blocks across the drive. Normally, this results in optimized storage space utilization and performance, but it can jeopardize your chances of success when recovering a file based on its signature because the signature indicating the start of the file may be located on a completely different part of the storage device than the signature indicate the file’s end.

> Last but not least, it’s worth pointing out that—just like all other recovery methods that don’t involve cutting-edge exploits—it’s not possible to recover data based on its signatures from an encrypted storage device that you can’t unlock. Until decrypted, such data is nothing but random gibberish to any recovery tool.



# some extra stuff explaination : 

![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png)
![alt text](image-6.png)
![alt text](image-7.png)
![alt text](image-8.png)
![alt text](image-9.png)
![alt text](image-10.png)
![alt text](image-11.png)
![alt text](image-12.png)



# code and its function explaintion:

> This project is signature-based recovery (file carving)

> __init__

>> initialize the recovery tool with parameter like source device / path , output dorectory , file tyes to recover and scan options
>> Sets up configuration, creates necessary directories, and initializes statistics tracking

> setup_logging

>> Configures logging to both console and a time stamped log file
>> Sets the level of detail in logs based on user preference

> _setup_timeout

>> Creates a signal handler to stop scanning after a specified timeout
>> Uses SIGALRM to interrupt the scan when the time limit is reached

> get_device_size

>> Determines the total size of the source device or file using several fallback methods:

>> Standard file size check for regular files

>> Linux blockdev command for block devices

>> IOCTL system calls (requires root access)

>> File seeking as a last resort

>> Returns a default 1GB size if all methods fail


> scan_device

>> The main method that orchestrates the entire scanning process
>> Opens the device, calculates its size, sets up timeout, and calls _scan_device_data
>> Handles exceptions and prints a summary when complete


> _scan_device_data

>> Performs the actual scanning of device data in blocks
>> Tracks progress and estimates remaining time
>> Searches for file signatures in each data block
>> When a signature is found, calls _recover_file to extract the file

> _validate_file_content

>> Reduces false positives by performing additional validation on found files
>> Checks for minimum size and searches for validation patterns specific to each file type

> _recover_file

>> Extracts a file from the device starting at a given position
>> Generates a unique filename and determines how to read the file data
>> Validates the file content and writes it to the output directory if valid

> _read_until_trailer

>> Reads data from the device until a known file ending (trailer) is found
>> Used for file types with known trailers during deep scans
>> Limits reading to the maximum allowed file size


> _read_file_heuristic

>> Used when a file's trailer is unknown or deep scan is disabled
>> Employs heuristics to determine where a file likely ends
>> Handles different file types with specific validation for Office documents


> _format_size

>> Utility method that converts byte sizes to human-readable formats (B, KB, MB, GB, TB)


> _print_summary

>> Generates and logs a comprehensive summary of the recovery operation
>> Shows statistics on files recovered by type, scan time, and total data processed






# difference between recovery between linux andn windows 

> The significant difference in recovery results between Linux and Windows (one file versus tons) stems from several key factors:

> Why Linux Recovers More Files

1. Direct Device Access: Linux provides lower-level, more direct access to storage devices. It allows programs to read raw data from the device without as many abstraction layers, exposing more data fragments that might be interpreted as files.

2. Fewer Filtering Mechanisms: Linux has fewer built-in filtering mechanisms when accessing raw devices, resulting in more potential file signatures being detected, including false positives.

3. Different I/O Subsystems: Linux's I/O subsystem is designed differently, allowing more granular access to physical sectors of storage media.

4. Permissive Access Control: When running with sudo/root privileges on Linux, the operating system grants nearly unrestricted access to hardware devices.

> Why Windows Recovers Fewer Files

1. Layered Storage Architecture: Windows has more abstraction layers between applications and physical storage, which may filter out certain data patterns.

2. File System Filtering: Windows may apply more aggressive filtering when accessing storage, even in administrator mode.

3. Access Restrictions: Windows enforces stricter security policies for direct device access, limiting what raw data can be read.

4. Built-in Data Validation: Windows may automatically validate file structures more strictly before presenting them to applications.


> Which Results Are More Accurate?

>> This is the key question. More files doesn't necessarily mean better recovery:

>> Linux results likely include many false positives - fragments of data that match file signatures but aren't actually complete, valid files.

>> Windows results are probably more conservative, showing only files that pass stricter validation, resulting in fewer but potentially more usable recovered files.

# recomendation

> For most users: Windows provides a more user-friendly experience with fewer false positives, making it easier to identify genuinely recoverable files without sorting through numerous corrupted ones.

> For forensic experts: Linux offers more comprehensive recovery potential, but requires more expertise to filter through the results and identify valid files.

> If you need to recover truly important data, I recommend:

1. Try Windows first for a cleaner initial result set

2. If critical files aren't found, try Linux for a more exhaustive search

3. For the most critical recoveries, consider professional data recovery services that use specialized hardware

> The ideal approach depends on your technical expertise and how important the data is - Windows for simplicity and fewer false positives, Linux for thoroughness when you're willing to sort through more potential results.


# challenge for next program development and improvement

1. design a webpage with a new file type request add ons
2. make this suitable for ~800+ signature
3. design for encrypted data storage
4. evaluate report for technically measure the effort of file recovery

# running on windows 

python file_recovery.py \\.\D: "C:\Users\muham\Documents\Recoveredfiles" --types jpg pdf zip docx png --deep-scan


# running on linux

Before we run this program on Linux, first plug your storage drive to your computer and run sudo fdisk -l to list all storage devices and their partitions.

Result: 
<img width="725" height="452" alt="image" src="https://github.com/user-attachments/assets/5770df32-410f-43cc-b7a6-4a271d46808a" />

The first listing (/dev/sda) is my Kali VM's storage. The second listing (/dev/sdc) is my flash drive that I plugged into my Kali. Even if you're on another flavor of Linux, it'll work the same. 

Next, navigate to the directory containing your code, create a folder to store the recovered files and run:

$ sudo python3 file_recovery.py /dev/sdc /home/kali/Documents/Recovered/ --types pdf docx jpg png zip --deep-scan

<<<<<<< HEAD:README
Notice I specified my flash drive /dev/sdc and I also specified the directory to save the recovered files. In this run, we are attempting to recover docx, pdfs, jpg, and zips.
=======
Notice I specified my flash drive /dev/sdc and I also specified the directory to save the recovered files. In this run, we are attempting to recover docx, pdfs, jpg, and zips.



>>>>>>> e5889102be7c0f958c62ea7b1858ccc6de42431d:README.md
