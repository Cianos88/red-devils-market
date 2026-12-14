# Research Answers

## 1. Python `requests` module

`requests` is a third-party Python library for sending HTTP requests to websites and web APIs. A program chooses a URL and method, such as `GET` to retrieve information or `POST` to send information. It can include query parameters, headers, authentication details or a request body. The server replies with a status code, headers and possibly a response body. The library provides methods for reading text, bytes or JSON from that reply.

If a supplier offered a product feed, I could use Requests to read its stock list. The URL below is illustrative.

```python
import requests

response = requests.get("https://example.com/api/products", timeout=10)
response.raise_for_status()
products = response.json()
```

The timeout limits how long the client waits to connect or for more data to arrive. `raise_for_status()` raises an exception for a 4xx or 5xx response. Calling `.json()` parses the response body; it does not by itself mean the HTTP request succeeded. [Requests Quickstart](https://requests.readthedocs.io/en/stable/user/quickstart/) and [Requests API reference](https://docs.python-requests.org/en/latest/api/)

## 2. JSON

JSON (JavaScript Object Notation) is a text format for exchanging structured data. It is commonly used by web APIs and applications. It represents objects as name/value pairs and arrays as ordered lists, with strings, numbers, booleans and `null` as basic values. Python includes a JSON encoder and decoder in its standard library. [RFC 8259](https://datatracker.ietf.org/doc/rfc8259/) and [Python `json` documentation](https://docs.python.org/3/library/json.html)

### Advantages

1. Its compact syntax usually takes less space to send than an equivalent XML document.
2. Its objects and arrays map naturally to dictionaries and lists in many programming languages.
3. It is straightforward for people to read and write for ordinary data structures.
4. It has broad support in browsers, programming languages and API tools.
5. Python can encode and decode it using the built-in `json` module, without installing an extra package.

### Disadvantages

1. The format has no comment syntax, so notes cannot be added inside a JSON document.
2. JSON has no built-in date, time or binary data types; these need agreed text or encoding conventions.
3. The core format does not define a schema system, so an application needs a separate convention or validation tool to enforce its expected fields and types.
4. It does not provide XML-style namespaces, which can make names from different data vocabularies harder to distinguish in a combined document.
5. Large or deeply nested JSON can still be difficult to read and validate, despite the compact syntax.

## 3. XML

XML (Extensible Markup Language) is a text format for representing structured information with named elements and attributes. It is used in configuration files, document formats and data exchange. XML namespaces can distinguish names from different vocabularies, and XML Schema can specify document structure and data types. [W3C XML 1.0](https://www.w3.org/TR/xml/), [Namespaces in XML](https://www.w3.org/TR/REC-xml-names/) and [W3C XML Schema](https://www.w3.org/XML/Schema)

### Advantages

1. Named start and end tags make the structure explicit and can help people inspect complex documents.
2. Elements can be nested to represent hierarchical information.
3. Attributes and elements allow information to be represented in different ways to suit the data.
4. Namespaces help combine elements from separate vocabularies without confusing matching names.
5. XML Schema can describe the permitted structure and data types, allowing documents to be validated against agreed rules.

### Disadvantages

1. Start and end tags repeat names, so XML is often longer than JSON for the same information.
2. Its markup makes it more cumbersome to write and edit by hand.
3. Applications generally need an XML parser and more code to navigate elements, attributes and namespaces.
4. XML does not have a single simple mapping to common programming-language data structures; the application must decide how to handle mixed content, attributes and repeated elements.
5. Schemas and namespaces add useful structure but also introduce extra files and rules that developers need to maintain and understand.

## 4. RESTful APIs

REST stands for Representational State Transfer. It is an architectural style for networked applications, rather than a programming language or data format. A RESTful API makes resources available at identifiable URLs. A client sends an HTTP request to a resource; the request method describes the action, and the response includes an HTTP status code and may include a representation such as JSON or XML. For example, a product API might use `GET /products/12` to retrieve a product, `POST /products` to submit a new one, `PUT` or `PATCH` to change it, and `DELETE` to remove it. HTTP defines the semantics of these methods and response status codes. [Fielding, Chapter 5](https://www.ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm) and [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)

RESTful APIs are used when different applications need to exchange data or request services over a network. Examples include a website displaying products supplied by a shop service, a mobile app accessing account data, or one service checking a payment with another. They let clients and servers be developed separately as long as both follow the API contract.

### Advantages

1. A consistent use of HTTP methods and status codes gives clients a familiar way to request, create, update and remove resources.
2. Client and server responsibilities can be separated, so either side can change without rewriting the other when the interface remains compatible.
3. Stateless requests can be handled independently, which makes it easier to distribute work across servers and recover from individual request failures.
4. Cacheable responses can be reused, reducing repeat requests and improving response times when the data is suitable for caching.
5. The same API can support different client types, such as browsers, mobile applications and other services.

### Disadvantages

1. Stateless requests may need to repeat authentication or other context, increasing the data sent with each request.
2. Caching can return out-of-date information if responses are cached for too long or cache rules are poorly managed.
3. HTTP request and response overhead can be inefficient for applications that need many small, tightly coupled exchanges.
4. A REST API still needs careful decisions about resource URLs, method behavior, status codes, validation, errors and version changes; HTTP does not design these details for the application.
5. A client may need several requests to complete an operation involving related resources, adding latency and requiring the client to handle partial failures.

## Sources

- [Requests Quickstart](https://requests.readthedocs.io/en/stable/user/quickstart/)
- [Requests API reference](https://docs.python-requests.org/en/latest/api/)
- [RFC 8259: The JavaScript Object Notation Data Interchange Format](https://datatracker.ietf.org/doc/rfc8259/)
- [Python `json` module documentation](https://docs.python.org/3/library/json.html)
- [W3C Extensible Markup Language (XML) 1.0](https://www.w3.org/TR/xml/)
- [W3C Namespaces in XML](https://www.w3.org/TR/REC-xml-names/)
- [W3C XML Schema](https://www.w3.org/XML/Schema)
- [Roy Fielding, Architectural Styles and the Design of Network-based Software Architectures, Chapter 5](https://www.ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
