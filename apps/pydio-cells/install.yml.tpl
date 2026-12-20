proxyconfigs:
  - binds:
      - 0.0.0.0:8080
    reverseproxyurl: @PYDIO_URL@
  - binds:
      - 0.0.0.0:8081
    reverseproxyurl: http://localhost:8350

frontendlogin: admin
frontendpassword: @ADMIN_PASSWORD@

dbconnectiontype: tcp
dbtcphostname: mysql
dbtcpport: 3306
dbtcpname: cells
dbtcpuser: pydio
dbtcppassword: @DB_PASSWORD@
