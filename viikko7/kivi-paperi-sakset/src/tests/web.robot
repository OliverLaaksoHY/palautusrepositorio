*** Settings ***
Resource  resource.robot
Suite Setup     Open And Configure Browser
Suite Teardown  Close Browser
Test Setup      Go To Home Page

*** Keywords ***
Play PvP Round
    [Arguments]  ${ekan_siirto}  ${tokan_siirto}
    Click  button >> text=${ekan_siirto}
    Get Text  body  *=  Toisen pelaajan vuoro
    Click  button >> text=${tokan_siirto}

*** Test Cases ***
Home Page Shows Game Mode Choices
    Get Text  body  *=  Kivi-paperi-sakset
    Get Text  body  *=  Pelaaja vs pelaaja
    Get Text  body  *=  Tekoälyä vastaan
    Get Text  body  *=  Parannettua tekoälyä vastaan

AI Game Registers A Round And Shows Score
    Click  css=button[value="b"]
    Get Text  body  *=  Peli käynnissä
    Click  button >> text=Kivi
    Get Text  body  *=  Sinä: kivi
    Get Text  body  *=  Vastustaja:
    Get Text  body  *=  Pelitilanne:

Invalid Move Ends Game
    Click  css=button[value="b"]
    Evaluate JavaScript  body  () => { const f = document.createElement('form'); f.method='POST'; f.action='/siirto'; const i=document.createElement('input'); i.name='siirto'; i.value='x'; f.appendChild(i); document.body.appendChild(f); f.submit(); }
    Get Text  body  *=  Peli päättyi

Player Vs Player Hides First Move Until Second Move
    Click  button >> text=Pelaaja vs pelaaja
    Click  button >> text=Kivi
    Get Text  body  *=  Toisen pelaajan vuoro
    Get Text  body  *=  Ensimmäisen pelaajan siirto vastaanotettu
    Click  button >> text=Sakset
    Get Text  body  *=  Sinä: kivi | Vastustaja: sakset
    Get Text  body  *=  Pelitilanne: 1 - 0

Game Does Not End At Three Wins Without Two Point Lead
    Click  button >> text=Pelaaja vs pelaaja
    Play PvP Round  Kivi  Sakset
    Play PvP Round  Sakset  Kivi
    Play PvP Round  Kivi  Sakset
    Play PvP Round  Sakset  Kivi
    Play PvP Round  Kivi  Sakset
    Get Text  body  *=  Pelitilanne: 3 - 2
    Get Text  body  not contains  Peli päättyi: voittoehdot täyttyivät.

Game Ends When Player Has Three Wins And Two Point Lead
    Click  button >> text=Pelaaja vs pelaaja
    Play PvP Round  Kivi  Sakset
    Play PvP Round  Kivi  Sakset
    Play PvP Round  Kivi  Sakset
    Get Text  body  *=  Pelitilanne: 3 - 0
    Get Text  body  *=  Sinä voitit pelin!
    Get Text  body  *=  Peli päättyi

Game Ends When Opponent Has Three Wins And Two Point Lead
    Click  button >> text=Pelaaja vs pelaaja
    Play PvP Round  Sakset  Kivi
    Play PvP Round  Sakset  Kivi
    Play PvP Round  Sakset  Kivi
    Get Text  body  *=  Pelitilanne: 0 - 3
    Get Text  body  *=  Vastustaja voitti pelin!
    Get Text  body  *=  Peli päättyi

Better AI Game Registers A Round
    Click  button >> text=Parannettua tekoälyä vastaan
    Click  button >> text=Paperi
    Get Text  body  *=  Sinä: paperi
    Get Text  body  *=  Vastustaja:
    Get Text  body  *=  Pelitilanne:
