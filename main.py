import requests
import selectorlib
import smtplib, ssl
import os
import time


URL = "https://programmer100.pythonanywhere.com/tours/"


# Use Headers if the script does not work with URL only)
# HEADERS = {
#     'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) '
#                   'Chrome/39.0.2171.95 Safari/537.36'}


def scrape(url):
    """Scrape the page source from URL"""
    response = requests.get(url)
    # , headers=HEADERS)
    source = response.text
    return source


def send_email(message):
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


def extract(source):
    extractor = selectorlib.Extractor.from_yaml_file("extract.yaml")
    value = extractor.extract(source)["tours"]
    return value


def store(extracted):
    with open("data.txt", "a") as file:
        file.write(extracted + "\n")


def read(extracted):
    with open("data.txt", "r") as file:
        return file.read()


if __name__ == "__main__":
    try:
        while True:
            scraped = scrape(URL)
            extracted = extract(scraped)
            print(extracted)

            content = read(extracted)
            if extracted not in content:
                store(extracted)
                if extracted != "No upcoming tours":
                    send_email("A new event was found")
            time.sleep(2)
    except KeyboardInterrupt:
        print("terminated by user")