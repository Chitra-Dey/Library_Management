A Library management system 
------
Authenticated users can borrow, return, and view books.

A user can borrow a maximum of 3 books at a time.

If the book is returned after the due date, a late fee of ₹50/day is charged.


for database there will be 
book model - id,book_name,book_author,avialable_count,total_bookcount

borrow model - id, user_id, book_id, borrow_date, due_date, return_date, fine(optional)

A User Table
A Userin Table



in routers there will be ----
book.py logic ----- GET /books/ → list all books

                    POST /books/ → create book

                    PUT /books/{id} → update

                    DELETE /books/{id}

borrow.py logic ----- POST /borrow/ → borrow book

                      POST /borrow/return → return book

                      GET /borrow/me → see my borrowed books

users.py logic ------ POST/register

                      POST/login

                      JWT logic                 




