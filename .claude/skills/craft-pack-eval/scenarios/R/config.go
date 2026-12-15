package g

type Config struct {
	Host string
	Port int
}

func NewConfig(host string, port int) Config {
	if host == "" {
		host = "localhost"
	}
	if port == 0 {
		port = 8080
	}
	return Config{Host: host, Port: port}
}
