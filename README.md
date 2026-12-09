# CKA Mock Exam

19 exam-style CKA tasks on the same topics as CKA-PREP-2025-v2, with new names and values. No hints.

## Start (Killercoda CKA playground)

```bash
git clone https://github.com/jembo99/cka-mock-exam.git ~/cka-mock-exam
cd ~/cka-mock-exam && bash bootstrap.sh
```

## Each question

```bash
scripts/setup_question.sh N       # set up the lab and print the task
scripts/validate-question.sh N    # check your work
scripts/cleanup-question.sh N     # clean up
```

Run Question 8 (CNI) last or in a fresh session: it changes cluster networking.
