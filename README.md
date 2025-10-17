# README #

This README would normally document whatever steps are necessary to get your application up and running.

### What is this repository for? ###

* Quick summary
* Version
* [Learn Markdown](https://bitbucket.org/tutorials/markdowndemo)

### How do I get set up? ###

* Summary of set up
* Configuration
* Dependencies
* Database configuration
* How to run tests
* Deployment instructions

### Contribution guidelines ###

* Writing tests
* Code review
* Other guidelines

### Who do I talk to? ###

* Repo owner or admin
* Other community or team contact


## 1. Neccesarry info iOS if testType=mobile-interact and webcam not needed needs to false

{
  "version": "1.0",
  "brand": "Apple",
  "modelName": "iphone 15",
  "serial": "00008120-0018551C1ABBA01E",
  "platform": "ios",
  "osVersion": "17",
  "modelNumber": "",
  "deviceParameters": {
    "controllerId": "gurgaon-mac2-hotstar",
    "webcam": false
    }}

## 2. by update API we can change webcam is True | False. by passing below payload.
{
  "version": "1.0",
  "brand": "Apple",
  "modelName": "iphone 15",
  "serial": "00008120-0018551C1ABBA01E",
  "platform": "ios",
  "osVersion": "17",
  "modelNumber": "",
  "deviceParameters": {
    "controllerId": "gurgaon-mac2-hotstar",
    "webcam": true,
    "webcam_serial_id":"12345",
    "camera_unique_id":"0x12"
    }
    }
