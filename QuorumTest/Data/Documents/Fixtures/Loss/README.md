Fake documents for the known-loss tests (Tests/Scripts/KnownLoss), which
cover the losses listed in
SaveAndLoad.md. Every file was made by make-fixtures.py from made-up text
and a 4 by 4 red square; none comes from a real document.

These files and the tests' expected results are fixed. Don't change them to
make a test pass: fix the reader, writer or control instead. Run the tests
with SourceCode/Runners/RunTests.quorum (and SourceCode/Runners/RunWebCheck.quorum for the web).
