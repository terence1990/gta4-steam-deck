#!/bin/bash
# Run this ON the Steam Deck (Desktop Mode terminal, Konsole). It needs your Deck
# sudo password; set one first with `passwd` if you have never set it.
set -e
sudo systemctl enable --now sshd
systemctl is-active sshd
echo "Hostname: $(hostname)  (try $(hostname).local from your computer)"
ip -4 -o addr show scope global | awk '{print "IP: " $4}'
