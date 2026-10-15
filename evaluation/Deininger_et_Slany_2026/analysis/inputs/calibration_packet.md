# Judge-Calibration Rating Packet (BLINDED)

72 generated Gherkin outputs, stratified across 3 input types and 8 (unnamed) models. For each item, read the source, then the generated Gherkin, and fill the matching row of `judge_calibration_sheet.csv`. Score EXACTLY as defined in `JUDGE_CALIBRATION_RUBRIC.md`. Do not try to guess the model.

## R001  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Contract Notice Selection, Qualification and Non-Exclusion Criteria

  Background:
    Given a contracting authority is preparing a contract notice
    And no Virtual Company Dossier (VCD) concept currently exists in the system

  Scenario: VCD concept is not available
    Given the contracting authority is defining evidence requirements
    When the contracting authority looks for a VCD concept
    Then the system shall confirm that no VCD concept currently exists

  Scenario: Contract notice includes mandatory criteria
    Given a contracting authority is publishing a contract notice
    When the contract notice is published
    Then the contract notice shall include the selection criteria
    And the contract notice shall include the qualification criteria
    And the contract notice shall include the non-exclusion criteria

  Scenario: Contracting authority specifies documentation or criteria
    Given a contracting authority is publishing a contract notice
    When the contracting authority defines the requirements for economic operators
    Then the contracting authority shall specify either the documentation to be submitted by the economic operator
    Or the contracting authority shall specify the qualitative selection and exclusion criteria to be fulfilled by the economic operator

  Scenario: Criteria conform to Directive 2004/18/EC Article 45
    Given a contracting authority defines qualitative selection and exclusion criteria
    When the criteria are published in the contract notice
    Then the criteria shall be consistent with Directive 2004/18/EC Article 45 concerning the personal situation of the candidate or tenderer

  Scenario: Handling countries that do not issue certain documents or certificates
    Given an economic operator is located in a country that does not issue certain required documents or certificates
    When the economic operator attempts to submit evidence for a given criterion
    Then the contracting authority shall take into account that such documents or certificates may not be available in that country

  Scenario: Mapping of evidences to corresponding criteria
    Given a set of qualitative selection and exclusion criteria is defined in the contract notice
    When the individual evidences are identified for each criterion
    Then each evidence shall be precisely indicated and mapped to the corresponding criterion
    And this mapping shall support economic operators in fulfilling their submission activity
````

---

## R002  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: THEMAS System Functionality

  Background:
    Given the THEMAS system is running on the Microsoft Windows NT operating system

  Scenario: Supervisor Reports
    Given the supervisor needs to run the system efficiently
    When the system generates reports
    Then the reports provide information to the supervisor

  Scenario: Thermostat Functionality
    Given a thermostat is connected to the THEMAS system
    When the thermostat provides data
    Then the data only includes temperature values and temperature settings

  Scenario: Signal Sent to Unit
    Given a signal is sent to a heating or cooling unit
    When the unit receives the signal
    Then the THEMAS system cannot determine if the signal was realized by the unit

  Scenario: Operating System Compatibility
    Given the THEMAS system is designed to run on the Microsoft Windows NT operating system
    When the system is installed on the operating system
    Then the system runs without errors

  Scenario: Internal Process Communications
    Given internal process communications are initiated
    When the communications are executed
    Then the communications operate on the Microsoft Windows NT operating system

  Scenario: Communication with Thermostats and Units
    Given communication with thermostats and heating and cooling units is initiated
    When the communication is executed
    Then the communication is done through the interface to these units
````

---

## R003  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Dispatch System

  Background:
    Given the dispatch system is operational

  Scenario: Call-taker creates an incident with location and priority
    Given a call-taker is logged into the dispatch system
    When the call-taker creates an incident with a location and a priority
    Then the incident shall be recorded with the specified location and priority

  Scenario: Nearest available unit is assigned to a dispatched incident
    Given an incident has been dispatched
    And multiple units are available at varying distances from the incident location
    When the system assigns a unit to the incident
    Then the nearest available unit shall be assigned to the incident

  Scenario: Prevent assigning a unit already committed to another incident
    Given a unit is currently committed to an incident
    When a dispatcher attempts to assign that unit to a different incident
    Then the assignment shall be rejected
    And the unit shall remain assigned only to its original incident

  Scenario: Record the timeline of status changes for an incident
    Given an incident exists in the system
    When the incident undergoes one or more status changes
    Then each status change shall be recorded with its corresponding timestamp
    And the recorded timeline shall reflect the full sequence of status changes for the incident

  Scenario: Escalate an incident that remains unassigned beyond the threshold time
    Given an incident has been created and remains unassigned
    When the elapsed time since creation exceeds the defined escalation threshold
    Then the incident shall be escalated

  Scenario: Incident is not escalated when assigned within the threshold time
    Given an incident has been created
    When a unit is assigned to the incident before the escalation threshold is reached
    Then the incident shall not be escalated
````

---

## R004  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Dataset deposit and maintenance through familiar tools

  Scenario: Deposit and maintain a dataset through a simple web interface
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through the web interface
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through the web interface
    And the depositor is not required to install additional software

  Scenario: Use a familiar University interface for dataset deposit
    Given a depositor is using the dataset deposit interface
    Then the interface is consistent with other University systems

  Scenario: Deposit and maintain a dataset through Pure
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through Pure
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through Pure

  Scenario: Manage research outputs from Pure as a single point of access
    Given a depositor manages research outputs in Pure
    When the depositor accesses dataset deposit and maintenance through Pure
    Then the depositor can manage datasets from the same system as their other research outputs

  Scenario: Deposit and maintain a dataset through a Virtual Research Environment
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through a Virtual Research Environment
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through the Virtual Research Environment

  Scenario: Deposit and maintain a dataset through another workflow tool
    Given a depositor has a dataset to deposit
    When the depositor deposits the dataset through a workflow tool
    Then the dataset is deposited
    And the depositor can maintain the deposited dataset through the workflow tool

  Scenario: Deposit existing dataset files without conversion
    Given a depositor has files for a dataset in their existing versions and formats
    When the depositor deposits the files
    Then the files are accepted for deposit without requiring the depositor to find different versions
    And the files are accepted for deposit without requiring the depositor to convert them to different formats
````

---

## R005  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Repository Access and Management

  Scenario: Faculty member accesses a collection in the repository
    Given I am a faculty member
    When I access a collection within the repository
    Then I should be able to obtain research materials

  Scenario: Faculty member directs students to an item in the repository
    Given I am a faculty member
    When I direct students to an item within the repository
    Then I should be able to facilitate my teaching by providing a link to the content

  Scenario: Cornell faculty member uploads data to the repository
    Given I am a Cornell faculty member
    When I upload data to the repository and associate it with a publication
    Then I should receive attribution for my data as well as my publications

  Scenario: Patron views upcoming reports/datasets
    Given I am a patron
    When I view the repository
    Then I should be able to see which reports/datasets are coming out and when

  Scenario: Patron selects/deselects reports/datasets for email notifications
    Given I am a patron
    When I select/deselect reports/datasets to be emailed when new versions are available
    Then I should be able to manage my email notifications for multiple reports/datasets at once
````

---

## R006  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: THEMAS reporting to supervisor
  As a supervisor
  I want to receive system reports
  So that the system can be run efficiently

  Scenario: Supervisor receives operational reports
    Given the THEMAS system is running
    When operational information is generated
    Then the system shall provide that information in the form of reports to the supervisor

Feature: Thermostat data provision

  Scenario: Thermostat provides only temperature values and settings
    Given a thermostat is connected to the THEMAS system
    When the system requests data from the thermostat
    Then the thermostat shall provide temperature values
    And the thermostat shall provide temperature settings
    And the thermostat shall provide no other data

Feature: Heating and cooling unit signal feedback

  Scenario: No confirmation signal is available after sending a signal to a unit
    Given the THEMAS system sends a signal to a heating or cooling unit
    When the system attempts to determine whether the signal was realized by the unit
    Then no signal shall be available to confirm that the sent signal was realized

Feature: Operating system platform

  Scenario: THEMAS runs on the required operating system
    Given the THEMAS system is deployed
    Then the system shall run on the Microsoft Windows NT operating system

  Scenario: Internal process communications operate on the required operating system
    Given the THEMAS system is running on Microsoft Windows NT
    When internal processes communicate with each other
    Then all internal process communications shall operate on the Microsoft Windows NT operating system

Feature: Communication with thermostats and units

  Scenario: Communication with a thermostat occurs through the interface
    Given the THEMAS system needs to communicate with a thermostat
    When the communication takes place
    Then the communication shall be done through the interface to the thermostat

  Scenario: Communication with a heating or cooling unit occurs through the interface
    Given the THEMAS system needs to communicate with a heating or cooling unit
    When the communication takes place
    Then the communication shall be done through the interface to the unit
````

---

## R007  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Deposit and maintain datasets through familiar interfaces

  Scenario: Deposit a dataset via the web interface without installing software
    Given a depositor has access to the web interface
    When the depositor deposits a dataset through the web interface
    Then the dataset is successfully deposited
    And the depositor is not required to install any additional software

  Scenario: Maintain an existing dataset via the web interface
    Given a depositor has previously deposited a dataset
    When the depositor updates the dataset through the web interface
    Then the changes to the dataset are saved

  Scenario: The web interface is consistent with other University systems
    Given a depositor uses other University systems
    When the depositor accesses the deposit web interface
    Then the interface presents a look and feel familiar from other University systems

  Scenario: Deposit a dataset through Pure
    Given a depositor manages research outputs in Pure
    When the depositor deposits a dataset through Pure
    Then the dataset is successfully deposited
    And the dataset is available alongside the depositor's other research outputs in Pure

  Scenario: Maintain a dataset through Pure
    Given a depositor has previously deposited a dataset through Pure
    When the depositor updates the dataset through Pure
    Then the changes to the dataset are saved

  Scenario: Deposit a dataset through a Virtual Research Environment
    Given a depositor works within a Virtual Research Environment
    When the depositor deposits a dataset through the Virtual Research Environment
    Then the dataset is successfully deposited

  Scenario: Maintain a dataset through a workflow tool
    Given a depositor works within a familiar workflow tool
    When the depositor updates a dataset through the workflow tool
    Then the changes to the dataset are saved

  Scenario: Deposit files in their existing version and format
    Given a depositor has files in their current version and format
    When the depositor deposits those files
    Then the files are accepted as provided
    And the depositor is not required to convert the files to another format
    And the depositor is not required to locate a different version of the files
````

---

## R008  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Depositing and maintaining datasets
  As a depositor, I want to deposit and maintain datasets through a simple web interface

  Background:
    Given I am a depositor

  Scenario: Deposit datasets through a simple web interface
    When I access the web interface
    Then I can deposit and maintain datasets without needing to install new software

  Scenario: Familiar user interface
    When I access the web interface
    Then the interface is familiar to me and consistent with other University systems

  Scenario: Deposit datasets through Pure
    When I access Pure
    Then I can deposit and maintain datasets as part of managing my research outputs

  Scenario: Deposit datasets through Virtual Research Environments and other workflow tools
    When I access a Virtual Research Environment or other workflow tool
    Then I can deposit and maintain datasets using tools I am familiar with

  Scenario: Deposit existing files
    Given I have files to deposit
    When I attempt to deposit the files
    Then I can deposit the files without needing to convert them to a different format
````

---

## R009  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Supervisor Reporting
  As a supervisor
  I want to access system reports
  So that I can run the system efficiently

  Scenario: Supervisor requests a system report
    Given the system has collected operational data
    When the supervisor requests a system report
    Then the system provides a report with efficiency information

Feature: Hardware Communication
  To monitor and control the environment
  The system must communicate with thermostats and HVAC units
  Following specific communication protocols

  Scenario: The system reads data from a thermostat
    Given a thermostat is connected to the system
    When the system requests data from the thermostat
    Then the data received contains only the current temperature value and the temperature setting

  Scenario: The system sends a command to an HVAC unit
    Given a heating or cooling unit is connected to the system
    When the system sends a signal to the unit
    Then the system does not expect or receive a confirmation that the signal was realized by the unit

  Scenario: All communication with hardware is through a defined interface
    Given a thermostat or HVAC unit is connected to the system
    When the system communicates with the device
    Then the communication is performed exclusively through the designated hardware interface

Feature: System Operating Environment
  To ensure stability and compatibility
  The system must run on its designated operating system
  And use its native communication mechanisms

  Scenario: Verifying the system's runtime environment
    Given the THEMAS system is running
    When the system's environment is checked
    Then the system must be running on the Windows NT operating system
    And all internal process communications must operate on that system
````

---

## R010  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: User Profile and Certification Application

  Scenario: Site member describes themselves on their own page
    Given I am a site member
    When I describe myself on my own page in a semi-structured way
    Then others should be able to learn about me from my page

  Scenario: Site member applies to become a Certified Scrum Practitioner
    Given I am a site member
    When I fill out an application to become a Certified Scrum Practitioner
    Then I should be able to submit the application for review

  Scenario: Practitioner includes additional details in their profile
    Given I am a Practitioner
    When I include additional details about myself in my profile page
    Then my experience should be showcased on my profile page

  Scenario: Site member applies to become a Certified Scrum Trainer
    Given I am a site member
    When I fill out an application to become a Certified Scrum Trainer
    Then I should be able to submit the application to teach CSM and CSPO courses

  Scenario: Trainer includes additional details in their profile
    Given I am a Trainer
    When I include additional details about myself in my profile page
    Then others should be able to learn about me and decide if I am the right trainer for them
````

---

## R011  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Dispatch System

  Scenario: Create an incident with location and priority
    Given a call-taker is logged into the system
    When the call-taker creates a new incident
    Then the incident should have a location
    And the incident should have a priority

  Scenario: Assign nearest available unit to dispatched incident
    Given an incident is created with a location
    And there are available units
    When the system assigns a unit to the incident
    Then the nearest available unit should be assigned to the incident

  Scenario: Prevent assigning a unit already committed to another incident
    Given a unit is committed to an existing incident
    When the system attempts to assign the unit to a new incident
    Then the system should prevent the assignment

  Scenario: Record timeline of status changes for each incident
    Given an incident is created
    When the status of the incident changes
    Then the system should record the timeline of status changes

  Scenario: Escalate unassigned incident beyond threshold time
    Given an incident is created and remains unassigned
    And the threshold time for assignment has passed
    When the system checks the status of the incident
    Then the incident should be escalated
````

---

## R012  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Site member profile and certification applications

  Scenario: Site member describes themselves in a semi-structured way
    Given I am a site member
    When I complete the semi-structured description fields on my profile page
    Then my description is saved to my profile page
    And other members can view my description on my page

  Scenario: Site member applies to become a Certified Scrum Practitioner
    Given I am a site member
    When I fill out and submit the Certified Scrum Practitioner application
    Then my application to become a Certified Scrum Practitioner is recorded

  Scenario: Practitioner adds additional profile details
    Given I am a certified Practitioner
    When I add additional details about my experience to my profile page
    Then the additional details are saved to my profile page
    And other members can view my experience details on my page

  Scenario: Site member applies to become a Certified Scrum Trainer
    Given I am a site member
    When I fill out and submit the Certified Scrum Trainer application
    Then my application to become a Certified Scrum Trainer is recorded

  Scenario: Trainer adds additional profile details
    Given I am a certified Trainer
    When I add additional details about myself to my profile page
    Then the additional details are saved to my profile page
    And other members can view my trainer details on my page
````

---

## R013  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application Management
  As a housing authority, I want to manage housing applications
  so that eligible applicants can be placed on a waiting list and offered housing units fairly.

  Scenario: Submitting a new housing application
    Given an individual is not on the housing waiting list
    When they apply for housing with their household details
    Then their application should be successfully submitted for processing

  Scenario: Placing an eligible applicant on the waiting list
    Given an applicant has submitted an application with details that meet eligibility criteria
    When their application is processed
    Then they should be placed on the waiting list according to their calculated priority

  Scenario: Attempting to submit a duplicate application
    Given an applicant already has an active application on the waiting list
    When they attempt to submit a new application
    Then the system should reject the new application
    And notify them that they already have an active application

  Scenario: Offering a unit to the highest-priority applicant
    Given a housing unit has become available
    And there are multiple eligible applicants on the waiting list
    When the system searches for a recipient for the available unit
    Then an offer should be made to the applicant with the highest priority

  Scenario: Applicant accepts a housing offer
    Given an applicant has been offered a housing unit
    When they formally accept the offer
    Then their acceptance should be recorded against their application
    And their application should be considered fulfilled and removed from the active waiting list

  Scenario: Applicant refuses a housing offer
    Given an applicant has been offered a housing unit
    When they formally refuse the offer
    Then their refusal should be recorded against their application
    And the system should proceed to offer the unit to the next applicant on the waiting list
````

---

## R014  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Peppol Contract Notice Publication Compliance

  Scenario: Contract Notice Includes Mandatory Criteria
    Given a contracting authority is publishing a contract notice
    When the notice is prepared for publication
    Then it must include selection criteria
    And it must include qualification criteria
    And it must include non-exclusion criteria

  Scenario: Specification of Documentation Requirements
    Given a contracting authority is publishing a contract notice
    When defining requirements for economic operators
    Then they must either specify required documentation
    Or they must specify qualitative selection criteria
    Or they must specify exclusion criteria

  Scenario: Compliance with Directive 2004/18/EC Article 45
    Given a contracting authority is defining selection criteria
    When the criteria are established
    Then they must be consistent with Directive 2004/18/EC Article 45 regarding personal situation of candidates

  Scenario: Handling of Non-Issuing Countries
    Given a contracting authority is requiring documentation
    When certain countries do not issue such documents
    Then the notice must account for this exception

  Scenario: Evidence to Criteria Mapping
    Given a contracting authority has defined selection criteria
    When individual pieces of evidence are specified
    Then there must be a precise mapping between each evidence and the criteria it validates
    And this mapping must be clearly indicated in the notice to support economic operators
````

---

## R015  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre Functionalities

  Scenario: Jobseeker registers and uploads a curriculum vitae
    Given a jobseeker is on the registration page
    When the jobseeker registers with valid details
    And uploads a curriculum vitae
    Then the jobseeker's account is created
    And the curriculum vitae is stored in the system

  Scenario: Employer posts a vacancy with required skills
    Given an employer is logged into the system
    When the employer posts a new vacancy
    And specifies the required skills for the vacancy
    Then the vacancy is listed in the system with the specified skills

  Scenario: Match jobseekers to vacancies based on declared skills
    Given there are jobseekers with declared skills in the system
    And there are vacancies with required skills in the system
    When the system processes the jobseeker and vacancy data
    Then jobseekers are matched to vacancies based on their declared skills

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the matched vacancy
    Then the application is submitted to the employer

  Scenario: Notify employer of a new application
    Given an employer has a vacancy posted in the system
    And a jobseeker applies to the vacancy
    When the application is received by the system
    Then the employer is notified of the new application
````

---

## R016  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Contract Notice Publication and Criteria Specification

  Scenario: Publishing a contract notice with criteria
    Given a contracting authority is preparing to publish a contract notice
    When the contract notice is published
    Then it shall include the selection, qualification, and non-exclusion criteria

  Scenario: Specifying documentation or criteria for economic operators
    Given a contracting authority is defining requirements for economic operators
    When specifying the requirements
    Then the authority must either specify the documentation to be submitted by the economic operator
    And the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator

  Scenario: Consistency with directive 2004/18/EC
    Given a contracting authority is setting criteria for economic operators
    When defining the criteria
    Then the criteria must be consistent with directive 2004/18/EC, Article 45

  Scenario: Consideration of document issuance by countries
    Given a contracting authority is specifying documentation requirements
    When considering the issuance of documents or certificates
    Then it must be taken into account that some countries do not issue such documents or certificates

  Scenario: Mapping evidences to criteria
    Given a contracting authority has defined criteria and evidences
    When linking individual evidences to criteria
    Then the link between individual evidences and the respective criteria must be precisely indicated and mapped
    And this mapping should support economic operators in their activity
````

---

## R017  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Member Profile Description
  As a site member
  I want to describe myself on my profile
  So others can learn about me

  Scenario: Add basic profile description
    Given I am a logged-in site member
    When I edit my profile description
    And I enter a biography about myself
    And I save my profile
    Then my biography should be visible on my public profile

Feature: Scrum Practitioner Application
  As a site member
  I want to apply to become a Certified Scrum Practitioner
  So I can earn that designation

  Scenario: Submit Practitioner application
    Given I am a logged-in site member
    When I navigate to the Practitioner application
    And I complete all required fields
    And I submit the application
    Then my application should be marked as pending review

  Scenario: Display practitioner details on profile
    Given I am a Certified Scrum Practitioner
    When I edit my profile
    And I add details about my Scrum experience
    And I save my profile
    Then my practitioner details should be visible on my public profile

Feature: Scrum Trainer Application
  As a site member
  I want to apply to become a Certified Scrum Trainer
  So I can teach and certify others

  Scenario: Submit Trainer application
    Given I am a logged-in site member
    When I navigate to the Trainer application
    And I complete all required fields
    And I submit the application
    Then my application should be marked as pending review

  Scenario: Display trainer details on profile
    Given I am a Certified Scrum Trainer
    When I edit my profile
    And I add details about my teaching experience
    And I save my profile
    Then my trainer details should be visible on my public profile
````

---

## R018  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: User Interaction with System Hyperlinks and User Management

  Scenario: Display hyperlinks and descriptions for user functions
    Given the user accesses the system interface
    When the system loads the user interface
    Then the system shall display the hyperlinks and descriptions for the user to perform the desired functions

  Scenario: User views hyperlinks and descriptions
    Given the user is on the system interface
    When the user looks at the interface
    Then the user shall be able to view the hyperlinks and descriptions listed

  Scenario: User selects a function by clicking a hyperlink
    Given the user is on the system interface
    When the user clicks on a hyperlink
    Then the system shall display the desired operational page for the user

  Scenario: Admin adds a new user with specified roles
    Given a user with admin privileges is logged into the system
    When the admin chooses to add a new user
    And the admin specifies the roles for the new user
    Then the system shall allow the admin to create a new user and associate the user with specified role(s)

  Scenario: Error message when adding an existing user
    Given a user with admin privileges is logged into the system
    When the admin attempts to add a new user
    And the new user is already found in the system
    Then the system shall display an error message indicating the user already exists
````

---

## R019  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Contract Notice Requirements
  As a contracting authority
  I want to ensure that contract notices include necessary information
  So that economic operators can understand the selection, qualification, and non-exclusion criteria

  Background:
    Given a contracting authority is publishing a contract notice

  Scenario: Contract notice includes selection, qualification, and non-exclusion criteria
    When a contracting authority publishes a contract notice
    Then the notice includes the selection, qualification, and non-exclusion criteria

  Scenario: Contract notice specifies required documentation or qualitative selection and exclusion criteria
    When a contracting authority publishes a contract notice
    Then the notice either specifies the documentation to be submitted by economic operators or the criteria of qualitative selection and exclusion

  Scenario: Criteria are consistent with directive 2004/18/EC
    Given a contracting authority has specified criteria in a contract notice
    Then the criteria are consistent with directive 2004/18/EC, Article 45

  Scenario: Criteria take into account countries that do not issue certain documents or certificates
    Given a contracting authority has specified criteria in a contract notice
    Then the criteria take into account that some countries do not issue certain documents or certificates

  Scenario: Link between individual evidences and respective criteria is precisely indicated and mapped
    Given a contracting authority has specified criteria in a contract notice
    Then the link between individual evidences and the respective criteria they may approve for is precisely indicated and mapped
````

---

## R020  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Dispatch System Incident Management

  Scenario: Creating a new incident
    Given a call-taker is logged into the system
    When they create a new incident with location "123 Main St" and priority "High"
    Then the incident should be recorded with location "123 Main St" and priority "High"

  Scenario: Assigning nearest available unit
    Given an incident exists with location "456 Oak Ave"
    And available units exist at locations "400 Oak Ave" and "500 Oak Ave"
    When the system assigns the nearest unit
    Then unit at "400 Oak Ave" should be assigned to the incident

  Scenario: Preventing assignment of committed unit
    Given a unit is already assigned to another incident
    When the system attempts to assign that unit to a new incident
    Then the assignment should be rejected
    And the unit should remain assigned to the original incident

  Scenario: Recording incident status timeline
    Given an incident exists in "Created" status
    When the incident status changes to "Assigned"
    Then the status change with timestamp should be recorded in the incident history
    And when the status changes to "Resolved"
    Then the status change with timestamp should be recorded in the incident history

  Scenario: Escalating unassigned incidents
    Given an incident has remained unassigned for 10 minutes
    And the escalation threshold is 5 minutes
    When the system checks for escalations
    Then the incident should be marked as "Escalated"
    And the appropriate supervisors should be notified
````

---

## R021  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Member Profile Page
  As a site member
  I want to describe myself on my own page in a semi-structured way
  So that others can learn about me

  Scenario: Site member creates a profile description
    Given I am a registered site member
    When I fill out the semi-structured fields on my profile page
    And I save my profile
    Then my profile page displays the information I provided
    And other members can view my profile description

  Scenario: Site member updates an existing profile description
    Given I am a registered site member with an existing profile
    When I update the semi-structured fields on my profile page
    And I save my profile
    Then my profile page reflects the updated information

Feature: Certified Scrum Practitioner Application
  As a site member
  I want to fill out an application to become a Certified Scrum Practitioner
  So that I can earn that designation

  Scenario: Site member submits a complete Certified Scrum Practitioner application
    Given I am a registered site member
    When I complete all required fields of the Certified Scrum Practitioner application
    And I submit the application
    Then the application is recorded as submitted
    And I receive confirmation that my application was received

  Scenario: Site member attempts to submit an incomplete Certified Scrum Practitioner application
    Given I am a registered site member
    When I submit the Certified Scrum Practitioner application with required fields missing
    Then the application is not submitted
    And I am informed which required fields are missing

Feature: Practitioner Profile Details
  As a Practitioner
  I want to include additional details about me in my profile page
  So that I can showcase my experience

  Scenario: Practitioner adds additional experience details to their profile
    Given I am a certified Scrum Practitioner
    When I add additional experience details to my profile page
    And I save my profile
    Then my profile page displays the additional experience details

  Scenario: Practitioner updates their showcased experience details
    Given I am a certified Scrum Practitioner with existing additional details on my profile
    When I update my experience details on my profile page
    And I save my profile
    Then my profile page reflects the updated experience details

Feature: Certified Scrum Trainer Application
  As a site member
  I want to fill out an application to become a Certified Scrum Trainer
  So that I can teach CSM and CSPO courses and certify others

  Scenario: Site member submits a complete Certified Scrum Trainer application
    Given I am a registered site member
    When I complete all required fields of the Certified Scrum Trainer application
    And I submit the application
    Then the application is recorded as submitted
    And I receive confirmation that my application was received

  Scenario: Site member attempts to submit an incomplete Certified Scrum Trainer application
    Given I am a registered site member
    When I submit the Certified Scrum Trainer application with required fields missing
    Then the application is not submitted
    And I am informed which required fields are missing

Feature: Trainer Profile Details
  As a Trainer
  I want to include additional details in my profile page about me
  So that others can learn about me and decide if I am the right trainer for them

  Scenario: Trainer adds additional details to showcase their training background
    Given I am a certified Scrum Trainer
    When I add additional details to my profile page
    And I save my profile
    Then my profile page displays the additional details
    And other members can view these details when deciding on a trainer

  Scenario: Trainer updates their additional profile details
    Given I am a certified Scrum Trainer with existing additional details on my profile
    When I update my additional details on my profile page
    And I save my profile
    Then my profile page reflects the updated details
````

---

## R022  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Incident Management
  As a dispatcher or call-taker, I need to manage emergency incidents
  to ensure a timely and effective response.

  Scenario: Create a new incident with location and priority
    Given a call-taker is logged into the system
    When the call-taker creates a new incident with priority "High" at "456 Elm Street"
    Then a new incident should exist with the status "New"
    And its location should be "456 Elm Street"
    And its priority should be "High"

  Scenario: Assign the nearest available unit to a dispatched incident
    Given a new incident exists for a location at "101 First Street"
    And unit "Medic 1" is available at "120 First Street"
    And unit "Medic 2" is available at "900 Ninth Street"
    When the incident is dispatched
    Then unit "Medic 1" should be assigned to the incident
    And the incident status should change to "Dispatched"

  Scenario: Prevent assigning a unit that is already committed
    Given unit "Engine 5" is committed to an active incident
    And a new incident is created at "321 Baker Street"
    When a dispatcher attempts to assign unit "Engine 5" to the new incident
    Then the system should prevent the assignment
    And the new incident should remain unassigned

  Scenario: Record the timeline of incident status changes
    Given a new incident has been created
    When the incident status is updated to "Dispatched"
    And the assigned unit reports they are "On Scene"
    And the incident is later marked as "Cleared"
    Then the incident's timeline must record the status changes in order: "New", "Dispatched", "On Scene", "Cleared"

  Scenario: Escalate an incident that remains unassigned beyond a time threshold
    Given the escalation threshold for "High" priority incidents is 5 minutes
    And a "High" priority incident is created and remains unassigned
    When 5 minutes have passed since the incident was created
    Then the incident's status should be "Escalated"
    And a supervisor should be notified
````

---

## R023  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: THEMAS System Core Requirements

  Feature: Supervisor Reporting
    As a supervisor, I need system reports so that I can run the system efficiently.

    Scenario: System provides operational reports to the supervisor
      Given the THEMAS system is operational
      When the supervisor requests a system report
      Then the system shall provide a report containing information needed to run the system efficiently

  Feature: Thermostat Data Scope
    As a system integrator, I need thermostats to expose only temperature-related data.

    Scenario: Thermostat exposes only temperature values and settings
      Given a thermostat is connected to the THEMAS system
      When the system queries the thermostat for data
      Then the thermostat shall only provide temperature values and temperature settings
      And the thermostat shall not provide any other type of data

  Feature: Heating and Cooling Unit Signal Confirmation
    As a system architect, I need to ensure the system does not rely on unit-side confirmation of signals.

    Scenario: No confirmation signal is available after sending a control signal
      Given a signal is sent to a heating or cooling unit
      When the THEMAS system attempts to determine whether the unit realized the signal
      Then no signal shall be available to confirm that the unit realized the sent signal

  Feature: Operating System Platform
    As a system architect, I need the THEMAS system to run on a specific operating system.

    Scenario: THEMAS system runs on Microsoft Windows NT
      Given the THEMAS system is deployed
      When the system is installed and executed
      Then the system shall run on the Microsoft Windows NT operating system

    Scenario: Internal process communications operate on Windows NT
      Given the THEMAS system is deployed
      When internal processes communicate with each other
      Then all internal process communications shall operate on the Microsoft Windows NT operating system

  Feature: Interface-Mediated Communication with Thermostats and Units
    As a system architect, I need all communication with thermostats and heating/cooling units to go through a defined interface.

    Scenario: Communication with thermostats occurs through the interface
      Given a thermostat is connected to the THEMAS system
      When the THEMAS system communicates with the thermostat
      Then the communication shall occur through the interface to the thermostat

    Scenario: Communication with heating and cooling units occurs through the interface
      Given a heating or cooling unit is connected to the THEMAS system
      When the THEMAS system communicates with the heating or cooling unit
      Then the communication shall occur through the interface to the heating or cooling unit
````

---

## R024  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: User Navigation and Admin Functions
  As a user
  I want to interact with the system through hyperlinks
  So I can perform desired functions

  Scenario: Viewing available functions
    Given I am on the system's main page
    When the page loads
    Then I should see hyperlinks with descriptions of available functions

  Scenario: Selecting a function
    Given I am viewing available function hyperlinks
    When I click on a hyperlink
    Then I should be taken to the corresponding operational page

  Feature: Admin User Management
    As an admin user
    I want to manage user accounts
    So I can control system access

    Scenario: Creating a new user
      Given I am logged in as an admin
      And I am on the user management page
      When I create a new user with valid details
      And I assign them specified roles
      Then the new user should be created successfully
      And the user should have the assigned roles

    Scenario: Attempting to create a duplicate user
      Given I am logged in as an admin
      And an existing user with username "testuser" exists
      And I am on the user management page
      When I attempt to create a new user with username "testuser"
      Then I should see an error message about duplicate users
````

---

## R025  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Contract notice criteria and evidence requirements

  Background:
    Given a contracting authority is preparing a contract notice

  Scenario: A published contract notice includes required criteria categories
    Given the contract notice is to be published
    When the contracting authority publishes the contract notice
    Then the contract notice shall include selection criteria
    And the contract notice shall include qualification criteria
    And the contract notice shall include nonexclusion criteria

  Scenario: A contract notice specifies documentation to be submitted
    Given the contract notice specifies the documentation that economic operators have to submit
    When the contracting authority publishes the contract notice
    Then the contract notice satisfies the requirement to state how economic operators must demonstrate compliance

  Scenario: A contract notice specifies qualitative selection and exclusion criteria to be fulfilled
    Given the contract notice specifies the qualitative selection criteria that economic operators have to fulfil
    And the contract notice specifies the exclusion criteria that economic operators have to fulfil
    When the contracting authority publishes the contract notice
    Then the contract notice satisfies the requirement to state how economic operators must demonstrate compliance

  Scenario: A contract notice cannot be published without documentation or fulfilment criteria
    Given the contract notice does not specify the documentation that economic operators have to submit
    And the contract notice does not specify the qualitative selection criteria that economic operators have to fulfil
    And the contract notice does not specify the exclusion criteria that economic operators have to fulfil
    When the contracting authority attempts to publish the contract notice
    Then the contract notice shall be rejected for publication

  Scenario: Personal situation criteria are consistent with Directive 2004/18/EC Article 45
    Given the contract notice contains criteria concerning the personal situation of a candidate or tenderer
    When the contracting authority publishes the contract notice
    Then those criteria shall be consistent with Directive 2004/18/EC Article 45

  Scenario: A contract notice with criteria inconsistent with Directive 2004/18/EC Article 45 is rejected
    Given the contract notice contains criteria concerning the personal situation of a candidate or tenderer
    And those criteria are not consistent with Directive 2004/18/EC Article 45
    When the contracting authority attempts to publish the contract notice
    Then the contract notice shall be rejected for publication

  Scenario: Evidence requirements take account of countries that do not issue documents or certificates
    Given the contract notice requires a document or certificate as evidence
    And a country does not issue that document or certificate
    When the evidence requirement is defined for that country
    Then the requirement shall indicate that the document or certificate is not issued by that country

  Scenario: Each individual evidence is mapped to the criteria it supports
    Given the contract notice defines individual evidences
    And the contract notice defines selection, qualification, or nonexclusion criteria
    When the contracting authority publishes the contract notice
    Then each individual evidence shall be precisely mapped to the criteria it may approve

  Scenario: A contract notice with unmapped evidence is rejected
    Given the contract notice defines an individual evidence
    And that evidence is not mapped to any criterion it may approve
    When the contracting authority attempts to publish the contract notice
    Then the contract notice shall be rejected for publication

  Scenario: Contract notice requirements do not depend on a VCD concept
    Given no VCD concept exists in the approved requirements
    When the contracting authority prepares or publishes a contract notice
    Then the contract notice requirements shall be expressed without relying on a VCD concept
````

---

## R026  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Access a collection within the repository
  As a faculty member
  I want to access a collection within the repository
  So that I can obtain research materials

  Scenario: Faculty member accesses a collection to obtain research materials
    Given a faculty member is authenticated in the repository
    And a collection of research materials exists
    When the faculty member opens the collection
    Then the research materials within the collection are available to the faculty member

Feature: Link to a repository item for teaching
  As a faculty member
  I want to direct students to an item within the repository
  So that I can facilitate my teaching

  Scenario: Faculty member obtains a link to a repository item
    Given a faculty member is authenticated in the repository
    And an item exists within the repository
    When the faculty member requests a link to the item
    Then a shareable link to the item is provided

  Scenario: Student accesses an item via the provided link
    Given a shareable link to a repository item has been provided to students
    When a student follows the link
    Then the student is directed to the item within the repository

Feature: Upload data and associate it with a publication
  As a Cornell faculty member
  I want to upload data to the repository and associate it with a publication
  So that I receive attribution for my data as well as my publications

  Scenario: Cornell faculty member uploads data and associates it with a publication
    Given a Cornell faculty member is authenticated in the repository
    And a publication exists in the repository
    When the faculty member uploads a dataset
    And the faculty member associates the dataset with the publication
    Then the dataset is linked to the publication
    And the faculty member is attributed for the dataset
    And the faculty member is attributed for the publication

Feature: Notification of upcoming reports and datasets
  As a patron
  I want to know which reports and datasets are coming out when
  So that I can access the latest report or dataset

  Scenario: Patron views the release schedule of reports and datasets
    Given a patron is viewing the repository
    And reports and datasets have scheduled release dates
    When the patron views the release information
    Then the patron sees which reports and datasets are coming out and when

Feature: Manage email subscriptions for report and dataset updates
  As a patron
  I want to select and deselect reports and datasets to be emailed
  So that I am notified when new versions are available

  Scenario: Patron selects a single report or dataset for email notifications
    Given a patron is viewing available reports and datasets
    When the patron selects a report or dataset for email notifications
    Then the patron is subscribed to email notifications for that report or dataset

  Scenario: Patron selects multiple reports or datasets at one time for email notifications
    Given a patron is viewing available reports and datasets
    When the patron selects multiple reports and datasets for email notifications at one time
    Then the patron is subscribed to email notifications for all selected reports and datasets

  Scenario: Patron deselects a report or dataset from email notifications
    Given a patron is subscribed to email notifications for a report or dataset
    When the patron deselects the report or dataset
    Then the patron is unsubscribed from email notifications for that report or dataset

  Scenario: Patron is emailed when a new version becomes available
    Given a patron is subscribed to email notifications for a report or dataset
    When a new version of the report or dataset becomes available
    Then the patron receives an email notification about the new version
````

---

## R027  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application

  Background:
    Given the public housing application system is available

  Scenario: Applicant applies for housing and declares household details
    Given an applicant with valid identification
    When the applicant submits a housing application including household details
    Then the application is recorded with the declared household details

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted an application and been determined eligible
    When the eligibility determination is confirmed
    Then the applicant is placed on the waiting list
    And the applicant's position on the waiting list reflects their priority ranking

  Scenario: Applicant is prevented from holding more than one active application
    Given an applicant already has an active application
    When the applicant attempts to submit a new application
    Then the new application is rejected
    And the existing active application remains unaffected

  Scenario: Available unit is offered to the highest-priority eligible applicant
    Given a unit becomes available
    And there are eligible applicants on the waiting list
    When the system selects an applicant to receive an offer
    Then the offer is made to the highest-priority eligible applicant on the waiting list

  Scenario: Applicant accepts an offer
    Given an applicant has received an offer for an available unit
    When the applicant accepts the offer
    Then the acceptance is recorded against the applicant's application

  Scenario: Applicant refuses an offer
    Given an applicant has received an offer for an available unit
    When the applicant refuses the offer
    Then the refusal is recorded against the applicant's application
````

---

## R028  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Depositing and maintaining datasets

  Scenario: Deposit datasets through a simple web interface
    Given I am a depositor
    When I access the web interface for depositing datasets
    Then I should be able to deposit datasets without installing new software

  Scenario: Familiar user interface for depositing datasets
    Given I am a depositor
    When I use the user interface for depositing datasets
    Then the interface should be familiar to me
    And it should feel like all the University systems are joined up

  Scenario: Deposit datasets through Pure
    Given I am a depositor
    When I deposit datasets through Pure
    Then I should have a single one-stop shop for managing my research outputs

  Scenario: Deposit datasets through Virtual Research Environments and workflow tools
    Given I am a depositor
    When I deposit datasets through Virtual Research Environments and other workflow tools
    Then I should be able to continue working with tools with which I'm familiar

  Scenario: Deposit existing files without conversion
    Given I am a depositor
    When I deposit the files that I have
    Then I should not need to spend time finding the right version or converting to the right format
````

---

## R029  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: THEMAS System Functionality

  Scenario: Providing reports to the supervisor
    Given the supervisor requests a report
    When the system generates the report
    Then the system should provide the report to the supervisor

  Scenario: Thermostat functionality
    Given a thermostat is operational
    When the thermostat measures temperature
    Then the thermostat shall provide the temperature value
    And the thermostat shall provide the temperature setting

  Scenario: Signal communication with heating or cooling units
    Given a signal is sent to a heating or cooling unit
    When the signal is sent
    Then no signal shall be available to determine if the signal was realized by the unit

  Scenario: Operating system compatibility
    Given the THEMAS system is installed
    When the system is run
    Then the system shall operate on the Microsoft ® Windows NT™ operating system

  Scenario: Internal process communications
    Given the internal processes are initiated
    When the processes communicate
    Then all communications shall operate on the Microsoft ® Windows NT™ operating system

  Scenario: Communication with thermostats and units
    Given a communication request is made to a thermostat or heating/cooling unit
    When the request is sent
    Then the communication shall be done through the interface to these units
````

---

## R030  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: User Profile and Certification Applications

  Background:
    Given I am a registered site member

  Scenario: Describe myself on my profile page
    When I navigate to my profile page
    And I enter my personal description in the provided fields
    Then my description should be saved successfully
    And it should be visible to other site members

  Scenario: Apply to become a Certified Scrum Practitioner
    When I navigate to the application page for Certified Scrum Practitioner
    And I fill out the application form with my details
    And I submit the application
    Then I should receive a confirmation of my application submission

  Scenario: Include additional details as a Practitioner
    When I navigate to my profile page as a Practitioner
    And I enter additional details about my experience
    Then my additional details should be saved successfully
    And they should be visible to other site members

  Scenario: Apply to become a Certified Scrum Trainer
    When I navigate to the application page for Certified Scrum Trainer
    And I fill out the application form with my details
    And I submit the application
    Then I should receive a confirmation of my application submission

  Scenario: Include additional details as a Trainer
    When I navigate to my profile page as a Trainer
    And I enter additional details about my training experience
    Then my additional details should be saved successfully
    And they should be visible to other site members
````

---

## R031  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Accessing and Sharing Repository Content

  Background:
    Given the repository contains research materials

  Scenario: Accessing a collection within the repository
    Given I am a faculty member
    When I search for a collection within the repository
    Then I can access the collection and its contents

  Scenario: Directing students to an item within the repository
    Given I am a faculty member
    And I have found an item within the repository
    When I share the link to the item with my students
    Then my students can access the item

  Scenario: Uploading data to the repository and associating it with a publication
    Given I am a Cornell faculty member
    And I have a publication and associated data
    When I upload the data to the repository and associate it with the publication
    Then the data is attributed to me along with the publication

  Scenario: Viewing upcoming reports and datasets
    Given I am a patron
    When I view the repository's upcoming content
    Then I can see which reports and datasets are scheduled for release

  Scenario: Selecting reports and datasets for email notifications
    Given I am a patron
    And I have selected reports and datasets to be notified about
    When new versions of the selected reports and datasets are available
    Then I receive an email notification about the new versions

  Scenario: Deselecting reports and datasets for email notifications
    Given I am a patron
    And I have previously selected reports and datasets to be notified about
    When I deselect the reports and datasets
    Then I no longer receive email notifications about new versions
````

---

## R032  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Dispatch System

  Scenario: Create an incident with location and priority
    Given a call-taker is authorized to create incidents
    When the call-taker creates an incident with location "123 Main Street" and priority "High"
    Then an incident shall exist with location "123 Main Street"
    And the incident shall have priority "High"

  Scenario: Assign the nearest available unit to a dispatched incident
    Given a dispatched incident exists at location "123 Main Street"
    And the incident is unassigned
    And the following units exist:
      | unit | status    | distance_to_incident |
      | U1   | available | 5 km                 |
      | U2   | available | 2 km                 |
      | U3   | available | 8 km                 |
    When the system assigns a unit to the incident
    Then unit "U2" shall be assigned to the incident

  Scenario: Do not assign a unit that is already committed to another incident
    Given a dispatched incident "INC-1" exists
    And unit "U1" is committed to incident "INC-1"
    And a dispatched incident "INC-2" exists
    And incident "INC-2" is unassigned
    And unit "U1" is the nearest unit to incident "INC-2"
    When the system assigns a unit to incident "INC-2"
    Then unit "U1" shall not be assigned to incident "INC-2"

  Scenario: Assign the nearest available unit when a nearer unit is committed
    Given a dispatched incident "INC-1" exists
    And unit "U1" is committed to incident "INC-1"
    And a dispatched incident "INC-2" exists
    And incident "INC-2" is unassigned
    And the following units exist:
      | unit | status    | distance_to_INC-2 |
      | U1   | committed | 1 km              |
      | U2   | available | 3 km              |
      | U3   | available | 6 km              |
    When the system assigns a unit to incident "INC-2"
    Then unit "U2" shall be assigned to incident "INC-2"
    And unit "U1" shall remain committed to incident "INC-1"

  Scenario: Record the timeline of status changes for an incident
    Given the current time is "2026-07-03T09:00:00Z"
    When a call-taker creates incident "INC-1" with location "123 Main Street" and priority "High"
    And the current time is "2026-07-03T09:01:00Z"
    And incident "INC-1" is dispatched
    And the current time is "2026-07-03T09:02:00Z"
    And unit "U1" is assigned to incident "INC-1"
    Then the timeline for incident "INC-1" shall contain the following status changes in order:
      | status     | timestamp              |
      | created    | 2026-07-03T09:00:00Z   |
      | dispatched | 2026-07-03T09:01:00Z   |
      | assigned   | 2026-07-03T09:02:00Z   |

  Scenario: Escalate an incident that remains unassigned beyond the threshold time
    Given the incident escalation threshold is 10 minutes
    And the current time is "2026-07-03T09:00:00Z"
    And dispatched incident "INC-1" is unassigned
    When the current time is "2026-07-03T09:11:00Z"
    And the system evaluates incidents for escalation
    Then incident "INC-1" shall be escalated

  Scenario: Do not escalate an incident before the threshold time has been exceeded
    Given the incident escalation threshold is 10 minutes
    And the current time is "2026-07-03T09:00:00Z"
    And dispatched incident "INC-1" is unassigned
    When the current time is "2026-07-03T09:10:00Z"
    And the system evaluates incidents for escalation
    Then incident "INC-1" shall not be escalated

  Scenario: Do not escalate an incident that has been assigned before the threshold time is exceeded
    Given the incident escalation threshold is 10 minutes
    And the current time is "2026-07-03T09:00:00Z"
    And dispatched incident "INC-1" is unassigned
    And the current time is "2026-07-03T09:05:00Z"
    And unit "U1" is assigned to incident "INC-1"
    When the current time is "2026-07-03T09:11:00Z"
    And the system evaluates incidents for escalation
    Then incident "INC-1" shall not be escalated
````

---

## R033  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application

  Scenario: Apply for housing and declare household details
    Given an applicant is accessing the system
    When the applicant submits an application with household details
    Then the application is successfully recorded in the system

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted an application
    And the applicant is eligible for housing
    When the application is processed
    Then the applicant is placed on the waiting list in order of priority

  Scenario: Prevent an applicant from holding more than one active application
    Given an applicant has an active application in the system
    When the applicant attempts to submit another application
    Then the system prevents the new application from being recorded

  Scenario: Offer an available unit to the highest-priority eligible applicant
    Given there is an available housing unit
    And there are eligible applicants on the waiting list
    When the system checks for available units
    Then the available unit is offered to the highest-priority eligible applicant

  Scenario: Record the applicant's acceptance or refusal of an offer
    Given an applicant has been offered a housing unit
    When the applicant responds to the offer with acceptance or refusal
    Then the applicant's response is recorded in the system
````

---

## R034  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Virtual Company Dossier (VCD) concept and contract notice criteria

  Scenario: Acknowledge that the VCD concept does not yet exist
    Given the current procurement landscape is assessed
    When the availability of a VCD concept is evaluated
    Then it shall be noted that such a VCD concept does not currently exist

  Scenario: Contract notice includes required criteria
    Given a contracting authority prepares a contract notice
    When the contracting authority publishes the contract notice
    Then the notice shall include the selection criteria
    And the notice shall include the qualification criteria
    And the notice shall include the non-exclusion criteria

  Scenario: Contracting authority specifies documentation to be submitted
    Given a contracting authority defines the requirements for economic operators
    When the contracting authority chooses to specify required documentation
    Then the contracting authority shall specify the documentation that has to be submitted by the economic operator

  Scenario: Contracting authority specifies qualitative selection and exclusion criteria
    Given a contracting authority defines the requirements for economic operators
    When the contracting authority chooses to specify qualitative criteria
    Then the contracting authority shall specify the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator

  Scenario: Criteria comply with Directive 2004/18/EC
    Given the contracting authority defines selection and exclusion criteria
    When the criteria are validated against the applicable legislation
    Then the criteria shall be consistent with Directive 2004/18/EC
    And the criteria shall account for Article 45 regarding the personal situation of the candidate or tenderer

  Scenario: Account for countries that do not issue required documents or certificates
    Given an economic operator is located in a country that does not issue a required document or certificate
    When the required evidence is requested
    Then the process shall take into account that such documents or certificates cannot be provided

  Scenario: Map individual evidences to the criteria they may satisfy
    Given individual evidences and their respective criteria are defined
    When the relationship between evidences and criteria is established
    Then the link between each individual evidence and the criteria it may approve for shall be precisely indicated and mapped
    And the mapping shall support economic operators in their activity
````

---

## R035  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Repository Access and Management for Faculty and Patrons

  Scenario: Faculty member accesses a collection within the repository
    Given I am a faculty member
    When I access a collection within the repository
    Then I should be able to obtain research materials

  Scenario: Faculty member directs students to an item within the repository
    Given I am a faculty member
    When I direct students to an item within the repository
    Then I should be able to facilitate my teaching by linking to content

  Scenario: Cornell faculty member uploads data and associates it with a publication
    Given I am a Cornell faculty member
    When I upload data to the repository
    And I associate it with a publication
    Then I should receive attribution for my data and publications

  Scenario: Patron checks release schedule of reports/datasets
    Given I am a patron
    When I want to know which reports/datasets are coming out
    Then I should be able to access the latest report/dataset release schedule

  Scenario: Patron selects/deselects reports/datasets for email notifications
    Given I am a patron
    When I select reports/datasets to be emailed
    And I deselect reports/datasets to be emailed
    Then I should be able to manage email notifications for new versions of reports/datasets
````

---

## R036  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Jobseeker registration and CV upload
  As a jobseeker
  I want to register and upload my curriculum vitae
  So that I can be considered for vacancies

  Scenario: Jobseeker registers and uploads a CV
    Given a person is not yet registered as a jobseeker
    When they register as a jobseeker
    And they upload a curriculum vitae
    Then their jobseeker account is created
    And the curriculum vitae is stored against their account

Feature: Employer vacancy posting
  As an employer
  I want to post a vacancy with required skills
  So that suitable jobseekers can be matched

  Scenario: Employer posts a vacancy with required skills
    Given a registered employer
    When the employer posts a vacancy specifying the required skills
    Then the vacancy is published
    And the required skills are recorded against the vacancy

Feature: Matching jobseekers to vacancies
  As the system
  I want to match jobseekers to vacancies based on declared skills
  So that jobseekers see relevant opportunities

  Scenario: Jobseeker is matched to a vacancy with overlapping skills
    Given a jobseeker with declared skills
    And a vacancy whose required skills overlap the jobseeker's declared skills
    When matching is performed
    Then the vacancy is presented to the jobseeker as a match

  Scenario: Jobseeker is not matched to a vacancy without overlapping skills
    Given a jobseeker with declared skills
    And a vacancy whose required skills do not overlap the jobseeker's declared skills
    When matching is performed
    Then the vacancy is not presented to the jobseeker as a match

Feature: Applying to a matched vacancy
  As a jobseeker
  I want to apply to a matched vacancy
  So that I can be considered for the role

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker who has been matched to a vacancy
    When the jobseeker applies to that vacancy
    Then the application is recorded against the vacancy

Feature: Employer notification of new applications
  As an employer
  I want to be notified when a new application is received
  So that I can review applicants promptly

  Scenario: Employer is notified of a new application
    Given a vacancy posted by an employer
    When a jobseeker submits an application to that vacancy
    Then the employer is notified that a new application has been received
````

---

## R037  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre

  Background:
    Given the employment services platform is available

  Scenario: Jobseeker registers and uploads a curriculum vitae
    Given a person wants to use the employment services platform as a jobseeker
    When they register an account and upload their curriculum vitae
    Then the jobseeker account is created
    And the curriculum vitae is stored against the jobseeker's profile

  Scenario: Employer posts a vacancy with required skills
    Given an employer is registered on the platform
    When the employer posts a vacancy specifying the required skills
    Then the vacancy is published
    And the vacancy record includes the specified required skills

  Scenario: Jobseeker is matched to a vacancy based on declared skills
    Given a jobseeker has declared their skills
    And a vacancy exists requiring skills that overlap with the jobseeker's declared skills
    When the matching process is run
    Then the jobseeker is presented as a match for that vacancy

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker has been matched to a vacancy
    When the jobseeker applies to that vacancy
    Then the application is recorded against the vacancy
    And the application is associated with the jobseeker's profile

  Scenario: Employer is notified of a new application
    Given a jobseeker has submitted an application to an employer's vacancy
    When the application is received by the platform
    Then the employer is notified of the new application
````

---

## R038  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: THEMAS System Functionality

  Scenario: Provide reports to the supervisor
    Given the system is operational
    When the system generates reports
    Then the reports should provide information to the supervisor
    And the information should enable efficient system operation

  Scenario: Thermostat functionality
    Given a thermostat is connected to the system
    When the thermostat provides data
    Then it should only provide temperature values
    And it should only provide temperature settings

  Scenario: Signal realization to heating or cooling units
    Given a signal is sent to a heating or cooling unit
    When the signal is processed
    Then no feedback signal should be available to the THEMAS system
    And the system should not determine if the signal was realized by the unit

  Scenario: Operating system compatibility
    Given the THEMAS system is installed
    When the system is running
    Then it should be compatible with Microsoft Windows NT operating system

  Scenario: Internal process communication
    Given the system is running on Microsoft Windows NT
    When internal processes communicate
    Then all communications should operate on this operating system

  Scenario: Communication with thermostats and units
    Given the system needs to communicate with thermostats or heating and cooling units
    When communication is initiated
    Then it should be done through the interface to these units
````

---

## R039  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application Management

  Scenario: Submit housing application with household details
    Given an applicant is not currently in the system
    When the applicant submits a housing application with valid household details
    Then the application should be recorded with all provided details
    And the applicant should be marked as not holding an active application

  Scenario: Process eligible applicant for waiting list
    Given an applicant has submitted a valid housing application
    And the applicant meets all eligibility criteria
    When the application is processed
    Then the applicant should be added to the waiting list
    And their priority should be calculated and recorded

  Scenario: Prevent multiple active applications
    Given an applicant already has an active housing application
    When the same applicant attempts to submit another application
    Then the system should reject the new application
    And notify the applicant about their existing active application

  Scenario: Offer available housing unit
    Given there is an available housing unit
    And there are applicants on the waiting list
    When the system processes housing offers
    Then the highest-priority eligible applicant should be selected
    And an offer should be recorded for the selected applicant
    And the applicant's waiting list status should be updated

  Scenario: Record applicant's response to offer
    Given an applicant has been made a housing offer
    When the applicant submits their response (acceptance or refusal)
    Then the system should record the response
    And update the application status accordingly
    And update the unit availability if accepted
````

---

## R040  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency incident dispatch management

  Background:
    Given the emergency dispatch system is operational

  Scenario: Call-taker creates an incident with location and priority
    Given a call-taker is handling an emergency call
    When the call-taker creates an incident with a location and a priority
    Then the incident is recorded with the specified location and priority

  Scenario: Assign the nearest available unit to a dispatched incident
    Given a dispatched incident at a known location
    And multiple available units at different distances from the incident
    When the system assigns a unit to the incident
    Then the nearest available unit is assigned to the incident

  Scenario: Prevent assigning a unit already committed to another incident
    Given a unit is already committed to another incident
    When an attempt is made to assign that unit to a new incident
    Then the assignment is rejected
    And the unit remains committed to its original incident

  Scenario: Record the timeline of status changes for an incident
    Given an existing incident
    When the incident's status changes over time
    Then each status change is recorded in the incident's timeline with its time of occurrence

  Scenario: Escalate an incident that remains unassigned beyond the threshold
    Given an incident that has remained unassigned
    When the unassigned duration exceeds the escalation threshold time
    Then the incident is escalated

  Scenario: Do not escalate an incident that is assigned within the threshold
    Given an unassigned incident
    When a unit is assigned before the escalation threshold time is exceeded
    Then the incident is not escalated
````

---

## R041  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application

  Scenario: Applicant applies for housing and declares household details
    Given an applicant is on the housing application page
    When the applicant submits their application with household details
    Then the application should be successfully submitted

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted a valid application
    When the application is processed
    Then the applicant should be placed on the waiting list according to their priority

  Scenario: Preventing multiple active applications
    Given an applicant has an active application
    When the applicant attempts to submit a new application
    Then the system should prevent the submission and display an error message

  Scenario: Offering an available unit to the highest-priority eligible applicant
    Given there is an available housing unit
    And there are eligible applicants on the waiting list
    When the system identifies the highest-priority eligible applicant
    Then the system should offer the available unit to that applicant

  Scenario: Recording applicant's acceptance or refusal of an offer
    Given an applicant has received an offer for a housing unit
    When the applicant accepts the offer
    Then the system should record the acceptance
    And the applicant's status should be updated accordingly

    When the applicant refuses the offer
    Then the system should record the refusal
    And the applicant's status should be updated accordingly
````

---

## R042  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application

  Scenario: Applicant applies for housing and declares household details
    Given a person who does not have an active application
    When the person applies for housing and declares their household details
    Then an active application is created for the person
    And the declared household details are recorded on the application

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant with a submitted application
    And the applicant is determined to be eligible
    When the application is processed
    Then the applicant is placed on the waiting list
    And the applicant's position on the waiting list reflects their priority

  Scenario: Applicant is prevented from holding more than one active application
    Given an applicant who already holds an active application
    When the applicant attempts to submit another application
    Then the new application is rejected
    And the applicant continues to hold only one active application

  Scenario: An available unit is offered to the highest-priority eligible applicant
    Given a unit becomes available
    And there are eligible applicants on the waiting list
    When the unit is offered
    Then the offer is made to the highest-priority eligible applicant

  Scenario: Applicant accepts an offer
    Given an applicant has received an offer for an available unit
    When the applicant accepts the offer
    Then the applicant's acceptance of the offer is recorded

  Scenario: Applicant refuses an offer
    Given an applicant has received an offer for an available unit
    When the applicant refuses the offer
    Then the applicant's refusal of the offer is recorded
````

---

## R043  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: 2010 Blitdraft function access and user administration

  Scenario: User views the hyperlinks and descriptions specified in the related UIS
    Given the related UIS specifies hyperlinks and descriptions for available functions
    When the user views the available functions
    Then the system displays all hyperlinks specified in the related UIS
    And the system displays the description for each hyperlink specified in the related UIS

  Scenario: User chooses a function by clicking its hyperlink
    Given the related UIS specifies a hyperlink for a function
    And the system is displaying that hyperlink
    When the user clicks the hyperlink
    Then the system displays the operational page specified for that function

  Scenario: Admin creates a new user and assigns specified roles
    Given a user has admin privileges
    And the new user is not found in the Blitdraft system
    When the admin creates the new user with specified role(s)
    Then the system adds the new user
    And the system associates the new user with the specified role(s)

  Scenario: Admin attempts to create a user that already exists
    Given a user has admin privileges
    And the new user is found in the Blitdraft system
    When the admin attempts to create the new user
    Then the system displays an error message
````

---

## R044  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public Housing Application Management

  Scenario: Applicant applies for housing and declares household details
    Given an applicant wants to apply for housing
    When the applicant submits their application
    Then the application should include household details

  Scenario: Place eligible applicant on the waiting list by priority
    Given an applicant has submitted a housing application
    And the applicant is eligible
    When the application is processed
    Then the applicant should be placed on the waiting list by priority

  Scenario: Prevent applicant from holding more than one active application
    Given an applicant has an active housing application
    When the applicant attempts to submit another application
    Then the system should prevent the submission of the new application

  Scenario: Offer available unit to highest-priority eligible applicant
    Given there is an available housing unit
    And there are eligible applicants on the waiting list
    When the system selects an applicant for the unit
    Then the unit should be offered to the highest-priority eligible applicant

  Scenario: Record applicant's acceptance or refusal of an offer
    Given an applicant has been offered a housing unit
    When the applicant responds to the offer
    Then the system should record the applicant's acceptance or refusal of the offer
````

---

## R045  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: THEMAS operational reporting, interfaces, and platform constraints

  Scenario: Supervisor receives operational reports
    Given a supervisor needs information to run THEMAS efficiently
    When the supervisor requests system reports
    Then THEMAS provides information to the supervisor in the form of reports

  Scenario: Thermostats provide only temperature-related data
    Given a thermostat is connected to THEMAS
    When THEMAS receives information from the thermostat
    Then the thermostat information consists only of temperature values and temperature settings

  Scenario: THEMAS cannot determine whether a heating unit realized a sent signal
    Given a heating unit is connected to THEMAS
    When THEMAS sends a signal to the heating unit
    Then no signal is available to THEMAS to determine whether the heating unit realized the sent signal

  Scenario: THEMAS cannot determine whether a cooling unit realized a sent signal
    Given a cooling unit is connected to THEMAS
    When THEMAS sends a signal to the cooling unit
    Then no signal is available to THEMAS to determine whether the cooling unit realized the sent signal

  Scenario: THEMAS runs on Microsoft Windows NT
    Given the operating system is Microsoft Windows NT
    When THEMAS is started
    Then THEMAS runs on Microsoft Windows NT

  Scenario: Internal process communications operate on Microsoft Windows NT
    Given THEMAS is running on Microsoft Windows NT
    When internal THEMAS processes communicate
    Then all internal process communications operate on Microsoft Windows NT

  Scenario Outline: External unit communication uses the unit interface
    Given a <unit> is connected to THEMAS
    When THEMAS communicates with the <unit>
    Then the communication is done through the interface to the <unit>

    Examples:
      | unit          |
      | thermostat    |
      | heating unit  |
      | cooling unit  |
````

---

## R046  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Dispatch System

  Background:
    Given the system is operational

  Scenario: Create an incident
    Given a call-taker is logged into the system
    When the call-taker creates an incident with a location and priority
    Then the incident should be recorded in the system

  Scenario: Assign the nearest available unit
    Given an incident has been created
    When the system assigns the nearest available unit to the incident
    Then the unit should be marked as dispatched to the incident

  Scenario: Prevent assigning a committed unit
    Given a unit is already committed to another incident
    When the system attempts to assign that unit to a new incident
    Then the unit should not be assigned to the new incident

  Scenario: Record timeline of status changes
    Given an incident exists in the system
    When the status of the incident changes
    Then the timeline of status changes should be recorded for that incident

  Scenario: Escalate unassigned incident
    Given an incident remains unassigned beyond the threshold time
    When the threshold time is reached
    Then the incident should be escalated according to the escalation protocol
````

---

## R047  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre

  Background:
    Given a jobseeker is on the registration page
    And an employer is on the vacancy posting page

  Scenario: Jobseeker registers and uploads a curriculum vitae
    When the jobseeker registers with their personal information
    And uploads their curriculum vitae
    Then the jobseeker should be successfully registered

  Scenario: Employer posts a vacancy with required skills
    When the employer posts a vacancy
    And specifies the required skills for the vacancy
    Then the vacancy should be successfully posted

  Scenario: Match jobseekers to vacancies based on declared skills
    Given a jobseeker with declared skills exists
    And a vacancy with matching required skills exists
    When the system processes the jobseekers and vacancies
    Then the jobseeker should be matched to the vacancy

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the matched vacancy
    Then the application should be successfully submitted

  Scenario: Notify employer when a new application is received
    Given an employer has posted a vacancy
    And a jobseeker has applied to that vacancy
    When the application is received
    Then the employer should be notified of the new application
````

---

## R048  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: System Navigation
  As a user, I want to see and use links to navigate to different functions
  so that I can perform tasks in the system.

  Scenario: User navigates to a function page
    Given a user is on a page displaying system functions
    Then the user should see hyperlinks for available functions with their descriptions
    When the user chooses a function by selecting its hyperlink
    Then the system should display the operational page for the chosen function

Feature: Admin User Creation
  As an administrator, I want to create new users
  so that they can access the system with appropriate permissions.

  Background:
    Given I am an administrator on the "Add New User" page

  Scenario: Administrator successfully adds a new user with specified roles
    When I create a new user with username "new.user" and the role "Editor"
    Then the system should confirm the user "new.user" has been created
    And the user "new.user" should be associated with the "Editor" role

  Scenario: Administrator attempts to add a user that already exists
    Given a user with the username "existing.user" already exists in the system
    When I attempt to create a new user with the username "existing.user"
    Then the system should display an error message indicating the user already exists
````

---

## R049  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre

  As a jobseeker or employer
  I want to use the employment services centre
  So that I can find employment or hire employees

  Background:
    Given the employment services centre is available

  Scenario: Jobseeker registration and CV upload
    Given a jobseeker is not registered
    When the jobseeker registers and uploads a curriculum vitae
    Then the jobseeker's registration is successful
    And the curriculum vitae is uploaded successfully

  Scenario: Employer posting a vacancy
    Given an employer is registered
    When the employer posts a vacancy with required skills
    Then the vacancy is posted successfully
    And the required skills are associated with the vacancy

  Scenario: Matching jobseekers to vacancies
    Given a jobseeker has registered and uploaded a curriculum vitae
    And an employer has posted a vacancy with required skills
    When the system matches jobseekers to vacancies
    Then the jobseeker is matched to the vacancy based on declared skills

  Scenario: Jobseeker applying to a matched vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the vacancy
    Then the jobseeker's application is received successfully

  Scenario: Notifying employer of new application
    Given a jobseeker has applied to a vacancy
    When the system notifies the employer
    Then the employer is notified of the new application
````

---

## R050  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Member Profiles and Certifications
  In order to represent myself and advance my professional standing
  As a user of the site
  I want to manage my profile and apply for certifications

  Background:
    Given the following users exist:
      | name      | role                          |
      | Sam       | Site Member                   |
      | Pat       | Certified Scrum Practitioner  |
      | Terry     | Certified Scrum Trainer       |

  Scenario: A site member can describe themselves on their profile page
    Given I am logged in as the "Site Member" Sam
    When I view my profile page
    Then I should see a section for my personal description

  Scenario: A site member can apply for Practitioner certification
    Given I am logged in as the "Site Member" Sam
    When I start an application for "Certified Scrum Practitioner"
    Then I should be presented with the practitioner application form

  Scenario: A Practitioner has an enhanced profile to showcase experience
    Given I am logged in as the "Certified Scrum Practitioner" Pat
    When I view my profile page
    Then I should see a section for my personal description
    And I should see a section to showcase my practitioner experience

  Scenario: A site member can apply for Trainer certification
    Given I am logged in as the "Site Member" Sam
    When I start an application for "Certified Scrum Trainer"
    Then I should be presented with the trainer application form

  Scenario: A Trainer has an enhanced profile for prospective students
    Given I am logged in as the "Certified Scrum Trainer" Terry
    When I view my profile page
    Then I should see a section for my personal description
    And I should see a section with my details for prospective students
````

---

## R051  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Repository Access and Data Management

  Background:
    Given I am a faculty member
    And I am logged into the repository

  Scenario: Accessing research materials
    When I access the collection within the repository
    Then I should be able to obtain research materials

  Scenario: Directing students to repository items
    When I select an item within the repository
    Then I should be able to obtain a link to that item
    And I can share the link with my students

  Scenario: Uploading data associated with a publication
    When I upload data to the repository
    And I associate the data with a publication
    Then I should receive attribution for both the data and the publication

  Background:
    Given I am a patron
    And I am logged into the repository

  Scenario: Accessing latest reports and datasets
    When I check for upcoming reports and datasets
    Then I should be informed of their release dates

  Scenario: Selecting reports and datasets for email notifications
    When I select multiple reports and datasets to be emailed
    And I confirm my selection
    Then I should receive email notifications when new versions are available for those selected items
````

---

## R052  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Dataset Deposit and Management

  Background:
    Given the depositor is logged into the web interface

  Scenario: Deposit datasets through a simple web interface
    When the depositor selects the option to deposit a dataset
    And the depositor uploads the dataset files
    Then the dataset should be successfully deposited
    And the depositor should receive a confirmation of the deposit

  Scenario: Maintain datasets through the web interface
    When the depositor accesses their deposited datasets
    And the depositor makes changes to a dataset
    Then the changes should be saved successfully
    And the depositor should receive a confirmation of the update

  Scenario: Familiar user interface for depositors
    Given the depositor is using the web interface
    Then the interface should be consistent with other University systems

  Scenario: Deposit datasets through Pure
    When the depositor chooses to deposit a dataset through Pure
    And the depositor uploads the dataset files
    Then the dataset should be successfully deposited in Pure
    And the depositor should receive a confirmation of the deposit

  Scenario: Deposit datasets through Virtual Research Environments
    When the depositor uses a Virtual Research Environment to deposit a dataset
    And the depositor uploads the dataset files
    Then the dataset should be successfully deposited
    And the depositor should receive a confirmation of the deposit

  Scenario: Deposit files without format conversion
    When the depositor uploads files in their original format
    Then the files should be accepted for deposit without requiring conversion
    And the depositor should receive a confirmation of the deposit
````

---

## R053  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Public Housing Application

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow an applicant to apply for housing and declare household details;
(b) place an eligible applicant on the waiting list by priority;
(c) prevent an applicant from holding more than one active application;
(d) offer an available unit to the highest-priority eligible applicant;
(e) record the applicant's acceptance or refusal of an offer.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Public housing application management

  Scenario: Applicant applies for housing with household details
    Given an applicant has no active housing application
    When the applicant submits a housing application with household details
    Then an active housing application is created for the applicant
    And the application includes the declared household details

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted a housing application
    And the applicant is eligible for housing
    And the applicant has a priority higher than Applicant B
    And Applicant B is on the waiting list
    When the applicant is added to the waiting list
    Then the applicant is on the waiting list
    And the applicant is ranked ahead of Applicant B

  Scenario: Applicant cannot hold more than one active application
    Given an applicant has an active housing application
    When the applicant submits another housing application
    Then the additional housing application is not created
    And the applicant still has only one active housing application

  Scenario: Available unit is offered to the highest-priority eligible applicant
    Given an available housing unit exists
    And Applicant A is eligible for housing
    And Applicant B is eligible for housing
    And Applicant A has higher priority than Applicant B
    And Applicant A and Applicant B are on the waiting list
    When the available unit is offered
    Then the offer is made to Applicant A
    And the offer is not made to Applicant B

  Scenario: Ineligible applicant is not selected over an eligible applicant for an available unit
    Given an available housing unit exists
    And Applicant A is not eligible for housing
    And Applicant B is eligible for housing
    And Applicant A has higher priority than Applicant B
    And Applicant A and Applicant B are on the waiting list
    When the available unit is offered
    Then the offer is made to Applicant B
    And the offer is not made to Applicant A

  Scenario Outline: Applicant response to an offer is recorded
    Given an applicant has received an offer for an available housing unit
    When the applicant <response> the offer
    Then the offer response is recorded as "<recorded_response>"

    Examples:
      | response | recorded_response |
      | accepts  | accepted          |
      | refuses  | refused           |
````

---

## R054  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
```gherkin
Feature: 2010 Blitdraft System Navigation and User Administration

  Background:
    Given the user is on the system home page

  Scenario: Display hyperlinks and descriptions for available functions
    Given the user is authenticated
    When the home page loads
    Then the system shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS

  Scenario: User views the listed hyperlinks and descriptions
    Given the hyperlinks and descriptions are displayed
    When the user views the home page
    Then the user shall be able to view the hyperlinks and descriptions listed

  Scenario: User selects a function by clicking a hyperlink
    Given the hyperlinks and descriptions are displayed
    When the user clicks a hyperlink
    Then the user shall have chosen the function associated with that hyperlink

  Scenario: System displays the operational page after hyperlink selection
    Given the user has clicked a hyperlink
    When the system processes the selection
    Then the system shall display the desired operational page for the user

  Scenario: Admin user creates a new user and assigns roles
    Given a user with admin privileges is logged in
    And the new user does not exist in the system
    When the admin adds a new user with specified role(s)
    Then the new user shall be created and associated with the specified role(s) in the system

  Scenario: System displays error when new user already exists
    Given a user with admin privileges is logged in
    And the new user already exists in the system
    When the admin attempts to add the new user
    Then the system shall display an error message indicating the new user is found in the system
```
````

---

## R055  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Access repository collections
  As a faculty member
  I want to access a collection within the repository
  So that I can obtain research materials

  Scenario: Faculty member browses a collection
    Given a collection exists within the repository
    When a faculty member accesses the collection
    Then the faculty member can view the research materials contained in the collection

Feature: Link to repository items
  As a faculty member
  I want to direct students to an item within the repository
  So that I can facilitate my teaching

  Scenario: Faculty member shares a direct link to an item
    Given an item exists within the repository
    When a faculty member obtains a link to the item
    And a student follows that link
    Then the student is taken directly to the referenced item

Feature: Data upload and publication attribution
  As a Cornell faculty member
  I want to upload data to the repository and associate it with a publication
  So that I receive attribution for my data as well as my publications

  Scenario: Faculty member uploads data and links it to a publication
    Given a Cornell faculty member has a publication registered in the repository
    When the faculty member uploads a dataset
    And associates the dataset with the publication
    Then the dataset is linked to the publication
    And the faculty member is recorded as the attributed contributor of both the dataset and the publication

Feature: Awareness of upcoming reports and datasets
  As a patron
  I want to know which reports/datasets are coming out when
  So that I can access the latest report/dataset

  Scenario: Patron views upcoming release information
    Given reports or datasets have scheduled release dates
    When a patron views the repository
    Then the patron can see the upcoming release dates for those reports/datasets

Feature: Email notification subscription for reports and datasets
  As a patron
  I want to select/deselect reports/datasets to be emailed
  So that I am notified when new versions are available

  Scenario: Patron subscribes to a single report/dataset for notifications
    Given a patron is viewing available reports/datasets
    When the patron selects a report/dataset to be emailed
    Then the patron is subscribed to receive email notifications when a new version of that report/dataset is available

  Scenario: Patron unsubscribes from a single report/dataset
    Given a patron is subscribed to email notifications for a report/dataset
    When the patron deselects that report/dataset
    Then the patron no longer receives email notifications for new versions of that report/dataset

  Scenario: Patron subscribes to multiple reports/datasets at once
    Given a patron is viewing available reports/datasets
    When the patron selects multiple reports/datasets to be emailed
    Then the patron is subscribed to receive email notifications for each selected report/dataset

  Scenario: Patron unsubscribes from multiple reports/datasets at once
    Given a patron is subscribed to email notifications for multiple reports/datasets
    When the patron deselects multiple reports/datasets
    Then the patron no longer receives email notifications for the deselected reports/datasets
````

---

## R056  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Contract Notice Criteria Management
  As a contracting authority, I need to define and publish clear, compliant, and complete criteria in a contract notice, so that economic operators understand the requirements.

  Background:
    Given a contracting authority user is logged into the system

  Scenario: Publishing a contract notice with all required criteria types
    Given the authority is creating a new contract notice
    When the authority includes selection, qualification, and non-exclusion criteria
    And the authority publishes the contract notice
    Then the published notice must contain the selection criteria
    And the published notice must contain the qualification criteria
    And the published notice must contain the non-exclusion criteria

  Scenario Outline: Specifying fulfillment requirements for economic operators
    Given the authority is defining requirements for a contract notice
    When the authority specifies <RequirementType>
    And the authority publishes the notice
    Then the published notice must clearly list the specified <RequirementType> for the economic operator

    Examples:
      | RequirementType                                                    |
      | the documentation to be submitted                                  |
      | the qualitative selection and exclusion criteria to be fulfilled   |

  Scenario: Ensuring criteria are compliant with directives
    Given the authority is defining criteria for a contract notice
    When the authority adds a criterion concerning the personal situation of a tenderer
    Then the system must validate that the criterion is consistent with directive 2004/18/EC, Article 45

  Scenario: Mapping evidence to criteria for clarity
    Given the authority has defined a set of criteria for a contract notice
    When the authority maps specific evidence types to each criterion
    And the contract notice is published
    Then an economic operator viewing the notice can see the precise mapping between each criterion and the evidence required to fulfill it

  Scenario: Accommodating criteria where official documents are unavailable
    Given the authority is defining a criterion that requires a certificate not issued in all countries
    When the authority adds this criterion to the contract notice
    Then the system must allow the authority to specify that alternative forms of evidence are acceptable
````

---

## R057  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Repository access, attribution, and report/dataset updates

  Scenario: Faculty member accesses a repository collection
    Given a collection exists in the repository with research materials
    When a faculty member accesses the collection
    Then the research materials in the collection are available to the faculty member

  Scenario: Faculty member links students to a repository item
    Given an item exists in the repository
    When a faculty member obtains a link to the item
    Then the link identifies that repository item
    And a student using the link can access the item

  Scenario: Cornell faculty member uploads data and associates it with a publication
    Given a Cornell faculty member has data to upload
    And a publication is available for association in the repository
    When the Cornell faculty member uploads the data to the repository
    And associates the uploaded data with the publication
    Then the repository stores the uploaded data
    And the repository records the association between the uploaded data and the publication
    And the repository attributes the uploaded data to the Cornell faculty member

  Scenario: Patron views report and dataset release information
    Given reports and datasets in the repository have release dates
    When a patron requests report and dataset release information
    Then the patron can see which reports and datasets are coming out
    And the patron can see when each report and dataset is coming out

  Scenario: Patron accesses the latest available report or dataset
    Given a report or dataset has multiple versions in the repository
    And a latest version is available
    When a patron accesses the report or dataset
    Then the latest available version is available to the patron

  Scenario: Patron selects multiple reports and datasets for email notification
    Given reports and datasets are available for new-version email notification
    When a patron selects multiple reports and datasets for email notification at one time
    Then the selected reports and datasets are subscribed for that patron
    When new versions of the selected reports or datasets are available
    Then the patron receives email notifications for the new versions

  Scenario: Patron deselects multiple reports and datasets from email notification
    Given a patron is subscribed to multiple reports and datasets for new-version email notification
    When the patron deselects multiple subscribed reports and datasets at one time
    Then the deselected reports and datasets are no longer subscribed for that patron
    When new versions of the deselected reports or datasets are available
    Then the patron does not receive email notifications for those new versions
````

---

## R058  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre

  Scenario: Jobseeker Registration and CV Upload
    Given a jobseeker is not registered
    When the jobseeker registers and uploads a curriculum vitae
    Then the jobseeker's profile is created with the uploaded CV

  Scenario: Employer Posts a Vacancy
    Given an employer is logged in
    When the employer posts a vacancy with required skills
    Then the vacancy is published with the specified skills

  Scenario: Matching Jobseekers to Vacancies
    Given there are jobseekers with declared skills
    And there are vacancies with required skills
    When the system matches jobseekers to vacancies
    Then jobseekers are matched to vacancies based on their declared skills

  Scenario: Jobseeker Applies to a Matched Vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the matched vacancy
    Then the application is recorded for the vacancy

  Scenario: Employer Notification of New Application
    Given an employer has posted a vacancy
    And a jobseeker has applied to the vacancy
    When the system processes the application
    Then the employer is notified of the new application
````

---

## R059  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Emergency Dispatch System

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a call-taker to create an incident with a location and priority;
(b) assign the nearest available unit to a dispatched incident;
(c) prevent assigning a unit that is already committed to another incident;
(d) record the timeline of status changes for each incident;
(e) escalate an incident that remains unassigned beyond a threshold time.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Emergency Dispatch System
  As a call-taker
  I want to manage incidents and units efficiently
  So that emergency responses are effective and timely

  Background:
    Given the system has a list of available units with their locations
    And the system has a list of incidents with their locations and priorities

  Scenario: Create an incident with location and priority
    Given a call-taker is logged in to the system
    When the call-taker creates a new incident with a location and priority
    Then the incident is added to the list of incidents
    And the incident has the specified location and priority

  Scenario: Assign the nearest available unit to a dispatched incident
    Given an incident is created and dispatched
    And there are available units in the system
    When the system assigns a unit to the incident
    Then the nearest available unit is assigned to the incident

  Scenario: Prevent assigning a unit that is already committed to another incident
    Given a unit is already assigned to an incident
    And another incident is created and dispatched
    When the system attempts to assign the unit to the new incident
    Then the system does not assign the unit to the new incident
    And an error message is displayed indicating the unit is already committed

  Scenario: Record the timeline of status changes for each incident
    Given an incident is created and dispatched
    And the incident status changes over time
    Then the system records the timeline of status changes for the incident

  Scenario: Escalate an incident that remains unassigned beyond a threshold time
    Given an incident is created and dispatched
    And the incident remains unassigned beyond the threshold time
    When the system checks the incident status
    Then the incident is escalated to the next level of priority
    And a notification is sent to the call-taker indicating the escalation
````

---

## R060  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Dataset Deposit
  As a depositor, I want multiple ways to deposit and maintain my datasets easily, using familiar interfaces and without needing to convert my files.

  Background:
    Given I am a logged-in depositor

  Scenario: Successfully deposit a dataset via the web interface
    When I start a new dataset deposit
    And I provide the required metadata
    And I upload a data file
    And I submit the deposit
    Then the dataset is successfully deposited
    And I can view the new dataset record

  Scenario: Maintain an existing dataset via the web interface
    Given I have a previously deposited dataset
    When I choose to edit the dataset's metadata
    And I update the title of the dataset
    And I save the changes
    Then the dataset's record should show the updated title

  Scenario Outline: Initiate a deposit from an external research management system
    Given I am working within the "<System>"
    And I have a research output ready for deposit
    When I choose to deposit the output from the "<System>" interface
    Then I am taken to the repository deposit form
    And the form is pre-populated with metadata from "<System>"

    Examples:
      | System                      |
      | Pure                        |
      | a Virtual Research Environment |

  Scenario: Deposit a dataset with multiple file formats
    Given I am starting a new dataset deposit
    When I upload a dataset containing a text file, a spreadsheet, and an image file
    And I complete the deposit submission
    Then the dataset is successfully deposited
    And the record contains all three uploaded files in their original format
````

---

## R061  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Function navigation via hyperlinks

  Background:
    Given the user is on a page that lists available functions

  Scenario: Hyperlinks and descriptions are displayed
    When the page is loaded
    Then the system displays the hyperlinks for the available functions as specified in the related UIS
    And the system displays the descriptions for the available functions

  Scenario: User views the listed hyperlinks and descriptions
    When the user reviews the listed functions
    Then the user can see the hyperlinks and their descriptions

  Scenario: User chooses a function by clicking its hyperlink
    Given the hyperlinks and descriptions are displayed
    When the user clicks a function hyperlink
    Then the system opens the desired operational page corresponding to that function

Feature: User administration

  Background:
    Given a user with admin privileges is authenticated

  Scenario: Admin creates a new user and associates roles
    Given a user does not already exist in the system
    When the admin adds the new user and associates the user with the specified roles
    Then the system creates the new user
    And the new user is associated with the specified roles

  Scenario: Admin attempts to create a user that already exists
    Given a user already exists in the system
    When the admin attempts to add that user
    Then the system displays an error message indicating the user is already found in the system
    And the system does not create a duplicate user
````

---

## R062  (user_stories)

**Source requirement(s):**

````
As a faculty member, I want to access a collection within the repository, so that I can obtain research materials.
As a faculty member, I want to direct students to an item within the repository, so that I can facilitate my teaching (i.e. desires ability to link to content).
As a Cornell faculty member, I want to upload data to the repository and associate it with a publication, so that I receive attribution for my data as well as my publications.
As a patron, I want to know which reports/datasets are coming out when, so that I can access latest report/dataset.
As a patron, I want to select/deselect reports/datasets to be emailed, possibly many at one time, when new versions are available.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Accessing and Sharing Repository Content

  Background:
    Given I am an authenticated user

  Scenario: Faculty accesses a collection to find materials
    Given I am a "faculty member"
    And a collection named "Quantum Physics Research" exists with research materials
    When I access the "Quantum Physics Research" collection
    Then I should see the list of research materials within it

  Scenario: Faculty gets a shareable link for a repository item
    Given I am a "faculty member"
    And I am viewing the item "Higgs Boson Discovery Data"
    When I request a direct link for the item
    Then I should be provided with a persistent, shareable link to "Higgs Boson Discovery Data"

Feature: Contributing Content to the Repository

  Scenario: Cornell faculty uploads data associated with a publication
    Given I am a "Cornell faculty member" and I am logged in
    And I have a publication titled "A Study of Gravitational Waves"
    When I upload a dataset named "LIGO Run 3 Data"
    And I associate it with the publication "A Study of Gravitational Waves"
    Then the dataset "LIGO Run 3 Data" should be available in the repository
    And it should be associated with the publication "A Study of Gravitational Waves"

Feature: Content Release Information and Notifications

  Scenario: Patron views the schedule for upcoming releases
    Given I am a patron
    And the following reports have scheduled release dates:
      | Title                  | Release Date |
      | Annual Economic Report | in 7 days    |
      | Climate Change Dataset | in 14 days   |
    When I view the upcoming release schedule
    Then I should see "Annual Economic Report" with its release date
    And I should see "Climate Change Dataset" with its release date

  Scenario: Patron subscribes to new version notifications for multiple items
    Given I am a patron and I am logged in
    And I am not subscribed to notifications for "Annual Economic Report" or "Quarterly Inflation Stats"
    When I select "Annual Economic Report" and "Quarterly Inflation Stats" and subscribe to new version notifications
    Then I should be subscribed to receive email notifications for new versions of those items

  Scenario: Patron unsubscribes from new version notifications
    Given I am a patron and I am logged in
    And I am subscribed to new version notifications for "Annual Economic Report"
    When I unsubscribe from new version notifications for "Annual Economic Report"
    Then I should no longer be subscribed to notifications for that item
````

---

## R063  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre

  Scenario: Jobseeker registers and uploads a curriculum vitae
    Given an unregistered jobseeker
    When the jobseeker registers with declared skills:
      | skill |
      | Java  |
      | SQL   |
    And the jobseeker uploads curriculum vitae "cv.pdf"
    Then the jobseeker is registered
    And curriculum vitae "cv.pdf" is associated with the jobseeker

  Scenario: Employer posts a vacancy with required skills
    Given a registered employer
    When the employer posts a vacancy "Software Developer" with required skills:
      | skill |
      | Java  |
      | SQL   |
    Then the vacancy "Software Developer" is available
    And the vacancy has the required skills:
      | skill |
      | Java  |
      | SQL   |

  Scenario: Jobseeker is matched to a vacancy based on declared skills
    Given a registered jobseeker with declared skills:
      | skill |
      | Java  |
      | SQL   |
    And a vacancy "Software Developer" with required skills:
      | skill |
      | Java  |
      | SQL   |
    When vacancy matching is performed
    Then the jobseeker is matched to the vacancy "Software Developer"

  Scenario: Jobseeker applies to a matched vacancy
    Given a registered jobseeker
    And the jobseeker is matched to the vacancy "Software Developer"
    When the jobseeker applies to the matched vacancy "Software Developer"
    Then an application from the jobseeker exists for the vacancy "Software Developer"

  Scenario: Employer is notified when a new application is received
    Given a registered employer posted the vacancy "Software Developer"
    And a registered jobseeker is matched to the vacancy "Software Developer"
    When the jobseeker applies to the matched vacancy "Software Developer"
    Then the employer is notified that a new application was received for the vacancy "Software Developer"
````

---

## R064  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: User Functionality and Administration

  Background:
    Given the system is initialized

  Scenario: Display hyperlinks and descriptions
    When the user accesses the system
    Then the system shall display the hyperlinks and descriptions for the user to perform the desired functions

  Scenario: View hyperlinks and descriptions
    When the user navigates to the functions page
    Then the user shall be able to view the hyperlinks and descriptions listed

  Scenario: Choose a function by clicking a hyperlink
    Given the user is on the functions page
    When the user clicks on a hyperlink
    Then the system shall display the desired operational page for the user

  Scenario: Add a new user with admin privileges
    Given the user has admin privileges
    When the user adds a new user with specified role(s)
    Then the new user shall be created and associated with the specified role(s)

  Scenario: Error message for existing user
    Given the user has admin privileges
    When the user attempts to add a new user that already exists in the system
    Then the system shall display an error message indicating the user is found in the system
````

---

## R065  (rfps)

**Source requirement(s):**

````
Request for Proposal (excerpt) — Employment Services Centre

3.2 Functional Requirements
The proposed solution shall, at a minimum:

(a) allow a jobseeker to register and upload a curriculum vitae;
(b) allow an employer to post a vacancy with required skills;
(c) match jobseekers to vacancies based on declared skills;
(d) allow a jobseeker to apply to a matched vacancy;
(e) notify an employer when a new application is received.

Responses shall describe how the proposed solution satisfies each of the above.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Employment Services Centre
  As a user of the employment services platform
  I want to connect jobseekers with employers
  So that jobseekers can find work and employers can fill vacancies

  Scenario: A jobseeker registers with a CV
    Given I am a new jobseeker visiting the platform
    When I register with my details and upload a CV listing my skills
    Then my jobseeker account should be created
    And my skills should be associated with my profile

  Scenario: An employer posts a new vacancy
    Given I am a registered employer
    When I post a new vacancy with a description and a set of required skills
    Then the new vacancy should be listed on the platform with the required skills

  Scenario: A jobseeker is matched to a suitable vacancy
    Given a jobseeker has a profile with specific skills
    And an employer has posted a vacancy that requires at least one of those skills
    When the system matches jobseekers to vacancies
    Then the jobseeker should see the vacancy in their list of matched jobs

  Scenario: A jobseeker applies for a matched vacancy
    Given a jobseeker is viewing a vacancy that matches their skills
    When they apply for the vacancy
    Then their application should be submitted for that vacancy

  Scenario: An employer is notified of a new application
    Given a jobseeker has applied for a vacancy posted by an employer
    When the system processes the new application
    Then the employer should receive a notification for the new application
````

---

## R066  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Member profiles and certification applications

  Background:
    Given a site member is signed in

  Scenario: Site member describes themself on their own page
    When the site member saves a semi-structured self-description for their own page
    Then the member's page includes the saved semi-structured self-description
    And other site visitors can learn about the member from that self-description

  Scenario: Site member applies to become a Certified Scrum Practitioner
    When the site member submits a Certified Scrum Practitioner application
    Then a Certified Scrum Practitioner application is recorded for the site member
    And the application identifies the site member as applying for the Certified Scrum Practitioner designation

  Scenario: Certified Scrum Practitioner adds practitioner details to their profile
    Given the site member is a Certified Scrum Practitioner
    When the site member saves additional practitioner details for their profile
    Then the member's profile includes the saved practitioner details
    And other site visitors can learn about the member's experience from those practitioner details

  Scenario: Site member applies to become a Certified Scrum Trainer
    When the site member submits a Certified Scrum Trainer application
    Then a Certified Scrum Trainer application is recorded for the site member
    And the application identifies the site member as applying for the Certified Scrum Trainer designation

  Scenario: Certified Scrum Trainer adds trainer details to their profile
    Given the site member is a Certified Scrum Trainer
    When the site member saves additional trainer details for their profile
    Then the member's profile includes the saved trainer details
    And other site visitors can learn about the trainer from those trainer details
````

---

## R067  (requirements)

**Source requirement(s):**

````
Requirements — 1998   Themas

R1. The system should provide information in the form of reports to the supervisor so that the system can be run efficiently.
R2. The thermostats shall only provide temperature values and temperature settings.
R3. When a signal is sent to a heating or cooling unit, no signal shall be available to allow the THEMAS system to determine if the signal sent to the unit was realized by the unit.
R4. The THEMAS system shall be designed to run on the Microsoft ® Windows NT™ operating system.
R5. All the internal process communications shall be designed to operate on this operating system.
R6. Any communication with the thermostats and heating and cooling units shall be done through the interface to these units.
````

**Generated Gherkin to rate:**

````gherkin
Feature: System Reports
  Scenario: Supervisor accessing system reports
    Given the system is running
    When the supervisor requests a system report
    Then the system should provide an efficiency report

Feature: Thermostat Functionality Restrictions
  Scenario: Thermostat data access
    Given a connected thermostat
    When querying thermostat data
    Then only temperature values and settings should be available

Feature: Unit Signal Handling
  Scenario: Sending signals to HVAC units
    Given an operational HVAC unit
    When the system sends a control signal to the unit
    Then no feedback signal about signal realization should be provided

Feature: System Compatibility
  Scenario: Checking operating system compatibility
    Given the system installation
    When checking the operating system
    Then it should be running on Microsoft Windows NT

Feature: Internal Communication
  Scenario: Verifying inter-process communication
    Given the system is running on Windows NT
    When internal processes communicate
    Then the communication should use Windows NT operating system mechanisms

Feature: External Device Communication
  Scenario: Communicating with thermostats and HVAC units
    Given configured thermostat and HVAC units
    When the system communicates with these devices
    Then all communication should occur through their designated interfaces
````

---

## R068  (user_stories)

**Source requirement(s):**

````
As a site member, I want to describe myself on my own page in a semi-structured way, so that others can learn about me.
As a site member, I want to fill out an application to become a Certified Scrum Practitioner, so that I can earn that designation.
As a Practitioner, I want to include additional details about me in my profile page, so that I can showcase my experience.
As a site member, I want to fill out an application to become a Certified Scrum Trainer, so that I can teach CSM and CSPO courses and certify others.
As a Trainer, I want to include additional details in my profile page about me, so that others can learn about me and decide if I am the right trainer for them.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Member Profile and Certification
  As a site member, I want to describe myself on my own page in a semi-structured way, 
  so that others can learn about me.

  Background:
    Given I am a site member

  Scenario: Describe myself on my profile page
    When I fill out my profile information
    Then my profile page displays my semi-structured description

  Scenario: Apply to become a Certified Scrum Practitioner
    When I fill out the Certified Scrum Practitioner application
    Then my application is submitted for review

  Scenario: Display additional details as a Certified Scrum Practitioner
    Given I am a Certified Scrum Practitioner
    When I add additional details to my profile
    Then my profile page displays my additional details

  Scenario: Apply to become a Certified Scrum Trainer
    When I fill out the Certified Scrum Trainer application
    Then my application is submitted for review

  Scenario: Display additional details as a Certified Scrum Trainer
    Given I am a Certified Scrum Trainer
    When I add additional details to my profile
    Then my profile page displays my additional details for others to learn about me
````

---

## R069  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Dataset Depositing and Maintenance

  Scenario: Deposit datasets through web interface
    Given I am an authenticated depositor
    When I access the depositing interface
    Then I should be able to deposit new datasets
    And I should be able to maintain existing datasets
    And I should not need to install additional software

  Scenario: Experience familiar university interface
    Given I am accessing the depositing system
    Then the interface should follow university design standards
    And the interface should integrate with other university systems seamlessly

  Scenario: Deposit datasets through Pure
    Given I am an authenticated Pure user
    When I navigate to the dataset depositing section
    Then I should be able to deposit new datasets
    And I should be able to maintain existing datasets
    And all functionality should be available within Pure

  Scenario: Deposit datasets through Virtual Research Environments
    Given I am working within my preferred Virtual Research Environment
    When I access the dataset depositing functionality
    Then I should be able to deposit new datasets
    And I should be able to maintain existing datasets
    And no additional tools should be required

  Scenario: Deposit existing files without conversion
    Given I have files ready for deposit
    When I initiate the deposit process
    Then I should be able to deposit the files in their current format
    And I should not be required to convert file formats
    And I should not be required to validate file versions
````

---

## R070  (requirements)

**Source requirement(s):**

````
Requirements — 2009   Peppol Approved

R1. It should be noted that such a VCD concept currently does not exist.
R2. When a contracting authority publishes a contract notice, it shall include the selection, qualification and nonexclusion criteria.
R3. Therefore the contracting authority must either specify the documentation that has to be submitted by economic operator or the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator.
R4. The criteria must be consistent with directive 2004/18/EC (EC 30.04.2004): Article 45 - Personal situation of the candidate or tenderer: e.g.
R5. Thereby it must be taken into account that some countries do not issue such documents or certificates (e.g.
R6. So the link between individual evidences and the respective criteria they may approve for (as listed above) must be precisely indicated and mapped in order to support economic operators in their activity.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Contract Notice Publication

  Scenario: Contracting authority publishes a contract notice
    Given a contracting authority is ready to publish a contract notice
    When the contracting authority publishes the contract notice
    Then the contract notice must include the selection criteria
    And the contract notice must include the qualification criteria
    And the contract notice must include the non-exclusion criteria

  Scenario: Documentation requirements for economic operators
    Given a contracting authority has published a contract notice
    When the contracting authority specifies documentation requirements
    Then the documentation that must be submitted by economic operators must be clearly defined
    And the criteria for qualitative selection and exclusion must be clearly defined

  Scenario: Compliance with directive 2004/18/EC
    Given the contracting authority has specified criteria
    When the criteria are reviewed
    Then the criteria must be consistent with directive 2004/18/EC
    And the criteria must include considerations from Article 45 regarding the personal situation of the candidate or tenderer

  Scenario: Consideration of document availability by country
    Given the contracting authority is aware of document availability issues
    When the criteria are defined
    Then the contracting authority must take into account that some countries do not issue certain documents or certificates

  Scenario: Mapping of evidences to criteria
    Given the contracting authority has defined criteria
    When the individual evidences are listed
    Then the link between individual evidences and the respective criteria must be precisely indicated
    And the mapping must support economic operators in their activity
````

---

## R071  (user_stories)

**Source requirement(s):**

````
As a depositor, I want to deposit and maintain datasets through a simple web interface, so that I don't need to install and learn new software to deposit.
As a depositor, I want to have a user interface that is familiar to me, so that I feel like all the University systems are joined up.
As a depositor, I want to deposit and maintain datasets through Pure, so that I have a single onestop shop for managing my research outputs.
As a depositor, I want to deposit and maintain datasets through Virtual Research Environments and other workflow tools, so that I can continue to work with tools with which I'm familiar.
As a depositor, I want to deposit the files that I have, so that I don't have to spend a lot of time finding the right version and converting to the right format.
````

**Generated Gherkin to rate:**

````gherkin
Feature: Dataset deposit and maintenance through multiple channels

  As a depositor
  I want to deposit and maintain datasets through familiar interfaces and tools
  So that I can manage my research outputs without additional software or effort

  Scenario: Deposit a dataset through the web interface without additional software
    Given I am a depositor with a dataset to submit
    When I access the deposit web interface using only my standard web browser
    Then I am able to deposit the dataset without installing any additional software
    And I am able to maintain the deposited dataset through the same web interface

  Scenario: Web interface reflects familiar University system styling
    Given I am a depositor who regularly uses other University systems
    When I access the deposit web interface
    Then the interface presents a look and feel consistent with other University systems
    And I recognise the interface as part of the joined-up University system landscape

  Scenario: Deposit and maintain a dataset through Pure
    Given I am a depositor managing my research outputs in Pure
    When I initiate a dataset deposit from within Pure
    Then the dataset is deposited without leaving Pure
    And I am able to maintain the deposited dataset from within Pure
    And Pure serves as a single point of access for managing my research outputs including datasets

  Scenario: Deposit and maintain a dataset through a Virtual Research Environment
    Given I am a depositor working within a Virtual Research Environment
    When I initiate a dataset deposit from within the Virtual Research Environment
    Then the dataset is deposited without switching to a separate deposit tool
    And I am able to maintain the deposited dataset from within the Virtual Research Environment

  Scenario: Deposit and maintain a dataset through another workflow tool
    Given I am a depositor working within a supported workflow tool other than Pure or a Virtual Research Environment
    When I initiate a dataset deposit from within that workflow tool
    Then the dataset is deposited without switching to a separate deposit tool
    And I am able to maintain the deposited dataset from within that workflow tool

  Scenario: Deposit files as they currently exist without conversion
    Given I have files in the format and version I currently use for my research
    When I deposit these files as a dataset
    Then the files are accepted in their existing format and version
    And I am not required to locate an alternative version of the files
    And I am not required to convert the files to a different format before deposit
````

---

## R072  (requirements)

**Source requirement(s):**

````
Requirements — 2010 Blitdraft

R1. System shall display the hyperlinks and descriptions for the user to perform the desired functions as specified in the related UIS.
R2. The User shall be able to view the hyperlinks and descriptions listed.
R3. The User shall be able to choose a function by clicking the hyperlink.
R4. The system shall display the desired operational page for the user after clicking the hyperlink.
R5. A user with admin privileges shall be able to Add/Create a new user and associate the user with specified role(s) in the system.
R6. The system shall display an error message if the new user is found in the [system name] system.
````

**Generated Gherkin to rate:**

````gherkin
Feature: User Interface and User Management

  Background:
    Given the system is displaying the hyperlinks and descriptions

  Scenario: User views hyperlinks and descriptions
    Given the user is logged in
    Then the user can view the hyperlinks and descriptions listed

  Scenario: User selects a function
    Given the user is logged in
    When the user clicks a hyperlink
    Then the system displays the desired operational page

  Scenario: Admin adds a new user
    Given the user is an admin
    When the admin attempts to add a new user with specified role(s)
    Then the system creates the new user and associates the user with the specified role(s)

  Scenario: Admin attempts to add an existing user
    Given the user is an admin
    When the admin attempts to add a new user that already exists in the system
    Then the system displays an error message
````

---
