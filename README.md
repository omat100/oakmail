# Oakmail

A lightweight desktop mail application built using Python. The project was created to explore how email systems work under the hood by directly interacting with mail servers using SMTP and IMAP protocols.

## Project Background

This project was originally started some time ago as an experiment to understand email communication without relying on a web browser. Since then, major email providers (such as Gmail) have significantly updated their authentication mechanisms, moving toward OAuth2 and stronger security models. Because of these changes, some of the original SMTP-based login approaches used in this project no longer work reliably.

## Current Status

The application currently demonstrates the core logic of sending and receiving emails through SMTP and IMAP. However, certain parts of the authentication flow and user interface need improvements to align with modern standards.

For the initial implementation, user credentials were temporarily stored in a local file (`info.txt`). This was done purely to simplify development and testing, but it is not a secure practice and will be replaced with a safer approach in future versions.

## Future Improvements

I am currently revisiting the project to improve both the design and underlying logic. Planned updates include:

* Implementing modern authentication methods where possible
* Improving the user interface and overall user experience
* Refactoring the internal logic for better reliability
* Replacing insecure credential storage with a safer alternative
* Cleaning up and modularizing the codebase

## Goal

The primary goal of this project is to better understand email protocols, authentication flows, and the architecture of a desktop-based mail client while continuously improving the implementation.

## Tech Stack

* Python
* PyQt5 (GUI)
* SMTP / IMAP protocols
* Standard Python networking libraries

