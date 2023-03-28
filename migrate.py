from run import db

if __name__ == "__main__":

    # Run this file directly to create the database tables.
    print("Creating database tables...")
    # create_all exec after import models.* otherwise it wont create tables
    db.create_all()
    print("Done!")

