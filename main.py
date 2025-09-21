import requests
import selectorlib
import smtplib, ssl
import os
import time
import sqlite3

# It may be more efficient to Open the connection once instead of as part of execution loop
# however it may lead to database locked errors

# connection = sqlite3.connect("data.db")


URL = "https://programmer100.pythonanywhere.com/tours/"


# Use Headers if the script does not work with URL only)
# HEADERS = {
#     'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) '
#                   'Chrome/39.0.2171.95 Safari/537.36'}


def scrape(url):
    # Function to scrape web page
    """Scrape the page source from URL"""
    response = requests.get(url)
    # , headers=HEADERS)
    source = response.text
    return source


def send_email(message):
    # Function to send email
    host = "smtp.gmail.com"
    port = 465

    username = "vpkamat@gmail.com"
    password = "bsfexfkyzokymiyb"

    receiver = "vinkamat10@gmail.com"
    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(host, port, context=context) as server:
        server.login(username, password)
        server.sendmail(username, receiver, message)

    print("email was sent")


def init_db():
    # Function to create database table if not existing already
    with sqlite3.connect("data.db") as connection:
        connection.execute('''
        CREATE TABLE IF NOT EXISTS events (
            band TEXT,
            city TEXT,
            date TEXT
        )
        ''')


def extract(source):
    # Function to extract data from webpage
    extractor = selectorlib.Extractor.from_yaml_file("extract.yaml")
    value = extractor.extract(source)["tours"]
    return value


def store(extracted):
    # Function to store data in SQL database
    row = extracted.split(",")
    row = [item.strip() for item in row]
    # Open db connection and write new records
    with sqlite3.connect("data.db", timeout=10) as connection:
        cursor = connection.cursor()
        cursor.execute("INSERT INTO events VALUES(?,?,?)", row)
        connection.commit()
    # Function to write to a file instead of db
    # with open("data.txt", "a") as file:
    #     file.write(extracted + "\n")


def read(extracted):
    # Function to read data from SQL database
    row = extracted.split(",")
    row = [item.strip() for item in row]
    band, city, date = row
    # Open db connection and read records matching with the extracted data
    with sqlite3.connect("data.db", timeout=10) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM events WHERE band=? AND city=? AND date=?", (band, city, date))
        rows = cursor.fetchall()
        print(rows)
    return rows

    # with open("data.txt", "r") as file:
    #     return file.read()


# Execute the programme; While Ture and time.sleep() to autorun programme as given intervals;
# try except clause to interrupt by keystroke

if __name__ == "__main__":
    try:
        init_db()
        while True:
            scraped = scrape(URL)
            extracted = extract(scraped)
            print(extracted)

            if extracted != "No upcoming tours":
                row = read(extracted)
                if not row:
                    store(extracted)
                    send_email(message="A new event was found")
            time.sleep(5)
    except KeyboardInterrupt:
        print("terminated by user")

    # if opening global connection, then below clause to close it
    # finally:
    #     connection.close()
