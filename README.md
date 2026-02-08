To build and run the project, run the following in order:
```
python3 gen_db.py
docker-compose up --build
```
Then open http://localhost:5001, you should see the website.
To stop the docker containers, just press CTRL+C.
Run `docker-compose down -v` only when you make changes to `gen_db.py`, as `gen_db.py` creates the database schema.