"""
Author: Tan Phat Nguyen
Assignment: #2
Description: Port Scanner — A tool that scans a target machine for open network ports
"""

# TODO: Import the required modules (Step ii)
# socket, threading, sqlite3, os, platform, datetime
import socket
import threading
import sqlite3
import os
import platform
import datetime



# TODO: Print Python version and OS name (Step iii)
print(f"Python Version: {platform.python_version()}")
print(f"Operating System: {platform.system()} {platform.release()}")


# TODO: Create the common_ports dictionary (Step iv)
# Add a 1-line comment above it explaining what it stores
# Common TCP/UDP ports and their associated services
# Dictionary of 12 common ports with their services and protocols

#this is used to store the common ports with their service names
common_ports = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    8080: "HTTP-Alt"
}

port = 80
status = "Open"
service = common_ports.get(port, "Unknown")
if port in common_ports:
  print(f"Port {port}: {status} ({service})")
else:
    print(f"Port {port} not found in dictionary.")



# TODO: Create the NetworkTool parent class (Step v)
# - Constructor: takes target, stores as private self.__target
# - @property getter for target
# - @target.setter with empty string validation
# - Destructor: prints "NetworkTool instance destroyed"
class NetworkTool:
    def __init__(self, target):
        self.__target = target

    @property
    def target(self):
        return self.__target

    @target.setter
    def target(self, value):
        if value:
            self.__target = value
        else:
            print("Target cannot be empty")

    def __del__(self):
        print("NetworkTool instance destroyed")


# Q3: What is the benefit of using @property and @target.setter?

# TODO: Your 2-4 sentence answer here... (Part 2, Q3)
    #It is to create a define and to access the private attribute __target, and to add validation logic when setting a new target value. 
    # The @property allows us to define a method that can be accessed like an attribute, while the @target.setter allows us to control how the target value is updated, not null String.
    # This encapsulation keep data safe and easy to maintain.





# Q1: How does PortScanner reuse code from NetworkTool?
# TODO: Your 2-4 sentence answer here... (Part 2, Q1)
# The PortScanner is reuse by using class inheriting from NetworkTool, 
# which allows it to access and use the target attribute and its validation logic without having to implement it again.

# TODO: Create the PortScanner child class that inherits from NetworkTool (Step vi)
# - Constructor: call super().__init__(target), initialize self.scan_results = [], self.lock = threading.Lock()
# - Destructor: print "PortScanner instance destroyed", call super().__del__()

class PortScanner(NetworkTool):
    def __init__(self, target):
        super().__init__(target)
        self.scan_results = []
        self.lock = threading.Lock()

    def __del__(self):
        print("PortScanner instance destroyed")
        super().__del__()
#
# - scan_port(self, port):
    def scan_port(self, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((self.target, port))

            if result == 0:
                print("Port {} is open".format(port))
                status = "Open"
            else:
                print("Port {} is closed".format(port))
                status = "Closed"

            service_name = common_ports.get(port, "Unknown")

            self.lock.acquire()
            self.scan_results.append((port, status, service_name))
            self.lock.release()

        except socket.error as errormessage:
            print(f"Error scanning port {port}: {errormessage}")
        finally:
            sock.close()

#     Q4: What would happen without try-except here?
#     TODO: Your 2-4 sentence answer here... (Part 2, Q4)
# Without try-except, any socket error (like connection refused, timeout, or network issues) would cause the program to crash. 
# This would prevent the scanner from completing its task and providing results for other ports. 
# The try-except block allows the program to handle these errors without corrupted the output.
# log the errors when there is except trigger, and continue scanning the remaining ports without interruption.
# 
#     - try-except with socket operations
#     - Create socket, set timeout, connect_ex
#     - Determine Open/Closed status
#     - Look up service name from common_ports (use "Unknown" if not found)
#     - Acquire lock, append (port, status, service_name) tuple, release lock
#     - Close socket in finally block
#     - Catch socket.error, print error message
#
# - get_open_ports(self):
#     - Use list comprehension to return only "Open" results
    def get_open_ports(self):
        return [result for result in self.scan_results if result[1] == "Open"]
#
#     Q2: Why do we use threading instead of scanning one port at a time?
#     TODO: Your 2-4 sentence answer here... (Part 2, Q2)
# Using threading allows us to scan multiple ports at the same time, which significantly reduces the total scanning time, increase performance when compared to scanning one port at a time.
#This better utilizes system resources and can provide faster results, especially when scanning a large range of ports.
#
# - scan_range(self, start_port, end_port):
#     - Create threads list
#     - Create Thread for each port targeting scan_port
#     - Start all threads (one loop)
#     - Join all threads (separate loop)
    def scan_range(self, start_port, end_port):
        threads = []
        for port in range(start_port, end_port + 1):
            thread = threading.Thread(target=self.scan_port, args=(port,))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()
       



# TODO: Create save_results(target, results) function (Step vii)
# - Connect to scan_history.db
# - CREATE TABLE IF NOT EXISTS scans (id, target, port, status, service, scan_date)
# - INSERT each result with datetime.datetime.now()
# - Commit, close
# - Wrap in try-except for sqlite3.Error
def save_results(target, results):
      try:
        connect = sqlite3.connect("scan_history.db")
        cursor = connect.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (id INTEGER PRIMARY KEY AUTOINCREMENT, target TEXT, port INTEGER,status TEXT,service TEXT,scan_date TEXT)''')
        for port, status, service in results:
            cursor.execute('INSERT INTO scans (target, port, status, service, scan_date) VALUES (?, ?, ?, ?, ?)', (target, port, status, service, datetime.datetime.now())
            )
        connect.commit()
        connect.close()
      except sqlite3.Error:
        print("Database error.")
        

# TODO: Create load_past_scans() function (Step viii)
# - Connect to scan_history.db
# - SELECT all from scans
# - Print each row in readable format
# - Handle missing table/db: print "No past scans found."
# - Close connection
def load_past_scans():
      try:
        connect = sqlite3.connect("scan_history.db")
        cursor = connect.cursor()
        cursor.execute('SELECT target, port, status, service, scan_date FROM scans')
        rows = cursor.fetchall()
        if rows:
            for target, port, status, service, scan_date in rows:
                    print(f"[{scan_date}] {target} : Port {port} ({service}) - {status}")
        else:
            print("No past scans found.")
        connect.close()
      except sqlite3.Error as e:
        print(f"Database error: {e}")

# ============================================================
# MAIN PROGRAM
# ============================================================
if __name__ == "__main__":
  
    # TODO: Get user input with try-except (Step ix)
    # - Target IP (default "127.0.0.1" if empty)
    # - Start port (1-1024)
    # - End port (1-1024, >= start port)
    # - Catch ValueError: "Invalid input. Please enter a valid integer."
    
    # - Range check: "Port must be between 1 and 1024."
    while True:
        try:
            targetIP = input("Enter target IP address (default \"127.0.0.1\" if empty): ")
            if targetIP == "":
                targetIP = "127.0.0.1"
            startPort = int(input("integer between 1 and 1024 "))
            endPort = int(input("integer between 1 and 1024, and must be greater than or equal to start port "))
            if startPort < 1 or startPort > 1024 or endPort < 1 or endPort > 1024:
                print("Port must be between 1 and 1024.")
            elif endPort < startPort:
               print("End port must be greater than or equal to start port.")  
            else:
                break 
        except ValueError:
         print("Invalid input. Please enter a valid integer.")
    # TODO: After valid input (Step x)
    # - Create PortScanner object
    # - Print "Scanning {target} from port {start} to {end}..."
    # - Call scan_range()
    # - Call get_open_ports() and print results
    # - Print total open ports found
    # - Call save_results()
    # - Ask "Would you like to see past scan history? (yes/no): "
    # - If "yes", call load_past_scans()
    scanner = PortScanner(targetIP)
    print(f"Scanning {targetIP} from port {startPort} to {endPort}...")
    scanner.scan_range(startPort, endPort)
    scanner.scan_range(startPort, endPort)
    open_ports = scanner.get_open_ports()
    print(f"--- Scan Results for {targetIP} ---")
    
    for port, status, service in open_ports:
     print(f"Port {port}: {status} ({service})")
    print("------")
    print(f"Total open ports found: {len(open_ports)}")
    save_results(targetIP, open_ports)
    user_verify = input("Would you like to see past scan history? (yes/no): ")
    if user_verify.lower() == "yes":
     load_past_scans()

# Q5: New Feature Proposal
# TODO: Your 2-3 sentence description here... (Part 2, Q5)
# Diagram: See diagram_101361487.png in the repository root 
# I would like to add a feature that classifies when open ports into different risk levels, such as high, medium, and low.
# I think it would be better to use nested 
# if-statements to check if a port belongs to certain known risky port numbers and label them accordingly.
# This makes it easier to see which ports is dangerous 
# without of just listing them right away.