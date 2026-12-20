*** Settings ***
Library  Browser

*** Variables ***
${SERVER}    127.0.0.1:5001
${DELAY}     0 seconds
${HOME_URL}  http://${SERVER}
${BROWSER}   chromium
${HEADLESS}  true

*** Keywords ***
Open And Configure Browser
    IF  $HEADLESS == 'true'
        New Browser  browser=${BROWSER}  headless=True
    ELSE
        New Browser  browser=${BROWSER}  headless=False  slowMo=${DELAY}
    END
    New Context

Home Page Should Be Open
    Get Title  ==  Kivi-paperi-sakset

Go To Home Page
    New Page  ${HOME_URL}
    Home Page Should Be Open
