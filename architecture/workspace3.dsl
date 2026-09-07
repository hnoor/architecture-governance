workspace "ARCH-003 violation" "Architecture scenario exceeding the maximum outgoing dependency limit" {

  model {
    Software_Developer = person "Person" "A person who uses the system" "Person"
    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"
      frontend = container "Frontend" {
        tags "webapp" "ui layer" "web browser"
      }
      api = container "API" {
        tags "api layer" "api"
      }
      backend = container "Backend" {
        tags "application" "service layer"
      }
      database = container "Database" {
        tags "database" "persistence layer"
      }
      notification = container "Notification Service" {
        tags "application" "service layer"
      }
      reporting = container "Reporting Service" {
        tags "application" "Service Layer"
      }
      audit = container "Audit Service" {
        tags "application" "Service Layer"
      }
      cache = container "Cache" {
        tags "cache" "persistence layer"
      }
      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"
      backend -> database "Uses"
      backend -> notification "Uses"
      backend -> reporting "Uses"
      backend -> audit "Uses"
      backend -> cache "Uses"
    }
    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {
    systemLandscape "system-landscape-arch-003" {
      include *
      autoLayout tb
      title "System Landscape"
    }
    container softwaresystem__1 "container-arch-003" {
      include *
      autoLayout tb
      title "Container View: ARCH-003 Violation"
    }
  }

}
